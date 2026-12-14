"""Optional Google Cloud REST adapter for the same versioned return contract."""

import base64
import io
import json
import re
from decimal import Decimal, InvalidOperation

from PIL import Image

from art_manifest import digest, indexed, read_json, require, write_json
from art_pack import package_file
from art_return import MAX_RETURN_BYTES, correction_inputs, ingest, tracked
from art_return_install import consumer_lock, replace
from art_return_pixels import file_image

MODELS = {"gemini-nano-banana-3"}


def prepare(session, batch, attempt, project, model, max_calls, estimate, budget):
    require(model in MODELS, "Model is outside the verified Google Cloud profile")
    require(re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", project), "Invalid Cloud project ID")
    try:
        estimate, budget = Decimal(estimate), Decimal(budget)
    except InvalidOperation as exc:
        raise ValueError("Enter decimal USD values") from exc
    require(estimate.is_finite() and budget.is_finite() and 0 < estimate <= budget
            and 1 <= max_calls <= 20 and estimate * max_calls <= budget,
            "Call estimate and limit must fit the explicit USD budget")
    page = session.layout(batch)
    attempts = session.attempts(batch)
    require(page["actionable"], f"{batch}: batch is protected")
    if attempt is None:
        require(len(attempts) == 1 and not attempts[0].exists(), "The batch already has a return or revision")
        page, _, _, _, _ = session.page_inputs(batch)
        prefix = page["path"]
        refs = indexed(session.plan["references"])
        # Rights are checked against the editorial manifest, independently
        # of the derived handoff list.
        authorized = {name for key, name in page["reference_cards"].items()
                      if session.record["reference_evidence"][key]["status"] == "portable"
                      and refs[key]["kind"] != "link" and all(refs[key]["rights"][flag]
                                                             for flag in ("upload", "redistribute"))}
        required = ["TARGET.png", "MASK.png"]
        require(all(re.fullmatch(r"refs/REF-[0-9]{3,}\.png", name) for name in authorized), "Unexpected reference path")
        data = {name: session.file(f"{prefix}/{name}") for name in [*required, *sorted(authorized)]}
        require(set(data) == set(page["upload"]), "Upload list differs from authorized attachments")
        prompt, size, expected = session.file(f"{prefix}/prompt.txt"), page["canvas"], page["return"]
    else:
        require(0 < attempt == len(attempts) - 1 and not attempts[attempt].exists(),
                "Only the pending correction attempt can be sent")
        packet = attempts[attempt].parent / "send"
        record = tracked(packet, "correction.json")
        _, _, base, _, _ = correction_inputs(session, batch, packet.parent)
        required = ["RETURN-BASE.png", "REVIEW-MASK.png"]
        data = {name: package_file(packet, record, name) for name in required}
        for key in record["edits"]:
            for ref_id, name, raw in session.reference_images(session.assets[key]):
                if ref_id in session.assets[key]["reference_ids"]:
                    local = "references/" + name.rsplit("/", 1)[1]
                    require(package_file(packet, record, local) == raw, f"Reference differs: {local}")
                    data[local] = raw
        require(set(data) == set(record["upload"]), "Correction upload list differs from authorized attachments")
        prompt, size, expected = package_file(packet, record, "prompt.txt"), base.size, record["return"]
    data = {**{name: data[name] for name in required}, **{name: data[name] for name in sorted(data)
                                                         if name not in required}}
    w, h = size
    require(512**2 <= w * h <= 2048**2 and max(w, h) <= 8 * min(w, h),
            "Canvas outside the verified custom-size profile. Try --full-page or the manual route.")
    require(len(data) <= 14 and sum(map(len, data.values())) <= 7_000_000, "Attachments exceed the local profile")
    images, parts = [], []
    for name, raw in data.items():
        with Image.open(io.BytesIO(raw)) as image:
            mime = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}.get(image.format)
            require(mime and not getattr(image, "is_animated", False), f"Unsupported Cloud attachment: {name}")
            image.verify()
        if name in required:
            file_image(raw)
        images.append({"path": name, "sha256": digest(raw), "bytes": len(raw)})
        parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(raw).decode("ascii")}})
    parts.append({"text": prompt.decode("utf-8")})
    body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": {
        "responseModalities": ["IMAGE"], "imageConfig": {
            "imageSize": f"{w}x{h}", "background": "TRANSPARENT", "imageOutputOptions": {"mimeType": "image/png"},
        },
    }}
    preview = {
        "manifest_sha256": session.hash, "batch": batch, "attempt": attempt, "model": model, "project": project,
        "endpoint": f"https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/{model}:generateContent",
        "images": images, "prompt_sha256": digest(prompt), "canvas": [w, h], "expected_filename": expected,
        "budget": {"usd": str(budget), "estimated_usd_per_call": str(estimate), "max_calls": max_calls},
        "image_config": body["generationConfig"]["imageConfig"],
    }
    preview["consent_sha256"] = digest(json.dumps(preview, sort_keys=True, separators=(",", ":")).encode())
    return preview, body


def extract_image(payload):
    candidates = payload.get("candidates", [])
    require(len(candidates) == 1 and candidates[0].get("finishReason") == "STOP",
            "Provider did not finish a single candidate")
    outputs = [part["inlineData"] for part in candidates[0].get("content", {}).get("parts", [])
               if not part.get("thought") and "inlineData" in part]
    require(len(outputs) == 1 and outputs[0].get("mimeType") == "image/png", "Expected one inline PNG output")
    raw = base64.b64decode(outputs[0]["data"], validate=True)
    require(len(raw) <= MAX_RETURN_BYTES, "Provider image exceeds the local file limit")
    return raw


def cloud_transport(url, body):
    try:
        import google.auth
        from google.auth.exceptions import GoogleAuthError
        from google.auth.transport.requests import AuthorizedSession
        from requests.exceptions import RequestException
    except ImportError as exc:
        raise ValueError("Live transport needs google-auth[requests] and operator ADC") from exc
    try:
        credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
        with AuthorizedSession(credentials, max_refresh_attempts=0) as client:
            with client.post(url, json=body, timeout=(10, 180), allow_redirects=False, stream=True) as response:
                require(response.status_code == 200,
                        f"Google Cloud HTTP {response.status_code}. Inspect billing and account before retrying.")
                chunks = bytearray()
                for chunk in response.iter_content(65536):
                    chunks.extend(chunk)
                    require(len(chunks) <= 32_000_000, "Cloud response exceeds the local inline limit")
                return json.loads(chunks)
    except (GoogleAuthError, RequestException) as exc:
        raise ValueError(f"Cloud transport {type(exc).__name__}; reconcile request status before retrying") from exc


def submit(session, preview, body, consent, retry_reason=None, *, transport=None):
    require(consent == preview["consent_sha256"], "Explicit consent must match the dry-run hash")
    batch, attempt = preview["batch"], preview["attempt"]
    folder = session.work / "cloud"
    folder.mkdir(exist_ok=True)
    ledger_path = folder / "ledger.json"
    with consumer_lock(folder):
        ledger = read_json(ledger_path) if ledger_path.exists() else {"scope": {
            field: preview[field] for field in ("manifest_sha256", "project", "model", "budget")
        }, "calls": []}
        require(all(preview[field] == value for field, value in ledger["scope"].items()),
                "Cloud budget, model and project are fixed in this session")
        calls = ledger["calls"]
        if any(row["batch"] == batch and row["attempt"] == attempt for row in calls):
            require(isinstance(retry_reason, str) and retry_reason.strip(),
                    "Previous call reserved for this request. Reconcile billing and provide --retry-reason.")
        require(len(calls) < preview["budget"]["max_calls"], "Cloud call budget exhausted")
        require(not session.attempts(batch)[attempt or 0].exists(), "A return arrived after preparing the request")
        record = {"batch": batch, "attempt": attempt, "consent_sha256": consent, "retry_reason": retry_reason,
                  "status": "reserved", "estimated_usd": preview["budget"]["estimated_usd_per_call"]}
        calls.append(record)

        def save():
            replace(ledger_path, (json.dumps(ledger, indent=2, sort_keys=True) + "\n").encode())

        save()
        try:
            result = (transport or cloud_transport)(preview["endpoint"], body)
            raw = extract_image(result)
            request = folder / f"call-{len(calls):02d}"
            request.mkdir()
            returned = request / preview["expected_filename"]
            returned.write_bytes(raw)
            record.update(status="received", raw_sha256=digest(raw))
            identifier = result.get("responseId")
            if isinstance(identifier, str) and re.fullmatch(r"[A-Za-z0-9_.=-]{1,100}", identifier):
                record["response_id"] = identifier
            save()
            return ingest(session, batch, returned, "api-export", attempt, transport_receipt={
                "consent_sha256": consent, "call": len(calls), "model": preview["model"],
                "response_id": record.get("response_id"),
            })
        except (ValueError, OSError, TypeError, KeyError):
            if record["status"] == "reserved":
                record["status"] = "needs-reconciliation"
            save()
            raise


def command(session, args):
    preview, body = prepare(session, args.batch, args.attempt, args.cloud_project, args.model, args.max_calls,
                            args.estimate_usd, args.budget_usd)
    if args.authorize is None:
        result = {**preview, "dry_run": True, "authorized_calls": 0}
        if args.out:
            require(not args.out.exists(), f"Output already exists: {args.out}")
            write_json(args.out, result)
        else:
            print(json.dumps(result, indent=2))
        return 0
    require(not args.out, "Use --out for the dry-run preview only")
    receipt = submit(session, preview, body, args.authorize, args.retry_reason)
    print("TECHNICAL_PASS" if receipt["technical_pass"] else "REJECTED")
    return 0 if receipt["technical_pass"] else 1
