import java.io.BufferedInputStream;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.zip.GZIPInputStream;
import me.lucko.spark.proto.SparkSamplerProtos.SamplerData;
import me.lucko.spark.proto.SparkSamplerProtos.ThreadNode;

// Source-file mode: java --class-path spark.jar SparkSummary.java local.sparkprofile
final class SparkSummary {
    public static void main(String... args) throws Exception {
        if (args.length < 1 || args.length > 2) {
            throw new IllegalArgumentException("Expected a Spark profile and optional maximum thread count");
        }
        int limit = args.length == 2 ? Integer.parseInt(args[1]) : 12;
        if (limit < 1 || limit > 100) {
            throw new IllegalArgumentException("Thread limit must be 1..100");
        }
        Path path = Path.of(args[0]);
        try (var raw = new BufferedInputStream(Files.newInputStream(path))) {
            raw.mark(2);
            boolean gzip = raw.read() == 0x1f && raw.read() == 0x8b;
            raw.reset();
            try (InputStream stream = gzip ? new GZIPInputStream(raw) : raw) {
                print(SamplerData.parseFrom(stream), limit);
            }
        }
    }

    private static void print(SamplerData profile, int limit) {
        if (!profile.hasMetadata() || profile.getThreadsCount() == 0) {
            throw new IllegalArgumentException("Profile has no sampler metadata or thread samples");
        }
        var metadata = profile.getMetadata();
        System.out.printf("mode=%s duration_ms=%d interval=%d threads=%d windows=%d%n",
            metadata.getSamplerMode(), metadata.getEndTime() - metadata.getStartTime(),
            metadata.getInterval(), profile.getThreadsCount(), profile.getTimeWindowsCount());
        System.out.println("thread\tweight\tstacks");
        profile.getThreadsList().stream().sorted(Comparator.comparingDouble(SparkSummary::weight).reversed())
            .limit(limit).forEach(thread -> System.out.printf(java.util.Locale.ROOT, "%s\t%.3f\t%d%n",
                thread.getName().replaceAll("[\\r\\n\\t]", " "), weight(thread),
                thread.getChildrenRefsCount() + thread.getChildrenCount()));
    }

    private static double weight(ThreadNode thread) {
        return thread.getTimesList().stream().mapToDouble(Double::doubleValue).sum();
    }
}
