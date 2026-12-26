package exporter;

import interfaces.IDataExporter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class CsvDataExporter implements IDataExporter {

    @Override
    public void export(String report) {

        String csv = "\"Laporan\"\n\""
                + report.replace("\"", "\"\"")
                        .replace("\n", " ")
                + "\"";

        try {
            Files.writeString(
                Path.of("laporan_kos.csv"),
                csv
            );

            System.out.println(
                "Laporan berhasil diekspor ke laporan_kos.csv"
            );

        } catch (IOException error) {
            throw new RuntimeException(
                "Gagal mengekspor CSV",
                error
            );
        }
    }
}