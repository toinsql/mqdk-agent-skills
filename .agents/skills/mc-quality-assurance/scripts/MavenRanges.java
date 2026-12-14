import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import org.apache.maven.artifact.versioning.DefaultArtifactVersion;
import org.apache.maven.artifact.versioning.InvalidVersionSpecificationException;
import org.apache.maven.artifact.versioning.VersionRange;

// Use the Maven artifact library from the resolved NeoForge classpath.
class MavenRanges {
    public static void main(String[] args) throws Exception {
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null; ) {
                var pair = line.split("\t", 2);
                try {
                    var range = VersionRange.createFromVersionSpec(pair[1]);
                    System.out.println(range.containsVersion(new DefaultArtifactVersion(pair[0])));
                } catch (InvalidVersionSpecificationException exception) {
                    System.out.println("invalid");
                }
            }
        }
    }
}
