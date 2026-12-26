package exporter;

import interfaces.IDataExporter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class JsonDataExporter implements IDataExporter {

    @Override
    public void export(String report) {

        String dataAman = report
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\n", "\\n")
                .replace("\r", "\\r");

        String json = "{\n"
                + "  \"laporan\": \"" + dataAman + "\"\n"
                + "}";

        try {
            Files.writeString(
                Path.of("laporan_kos.json"),
                json
            );

            System.out.println(
                "Laporan berhasil diekspor ke laporan_kos.json"
            );

        } catch (IOException error) {
            throw new RuntimeException(
                "Gagal mengekspor JSON",
                error
            );
        }
    }
}