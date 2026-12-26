import interfaces.IReportGenerator;
import interfaces.IDataExporter;

import reporting.ReportService;
import reporting.SummaryReportGenerator;
import reporting.DetailedReportGenerator;

import exporter.CsvDataExporter;
import exporter.JsonDataExporter;

public class MainMateri3 {

    public static void main(String[] args) {

        String dataKos =
                "Total kamar: 5\n"
                + "Total penghuni: 4\n"
                + "Total keluhan: 10\n"
                + "Keluhan selesai: 3\n"
                + "Keluhan belum selesai: 7";

        System.out.println("==================================");
        System.out.println("PENGUJIAN SOLID MATERI 3 KOSMANAGE");
        System.out.println("==================================");

        // Implementasi pertama melalui interface
        IReportGenerator generator1 =
                new SummaryReportGenerator();

        IDataExporter exporter1 =
                new CsvDataExporter();

        ReportService service1 =
                new ReportService(generator1, exporter1);

        System.out.println("\nPENGUJIAN 1: LAPORAN RINGKAS + CSV");

        service1.processReport(dataKos);

        // Implementasi kedua melalui interface
        IReportGenerator generator2 =
                new DetailedReportGenerator();

        IDataExporter exporter2 =
                new JsonDataExporter();

        ReportService service2 =
                new ReportService(generator2, exporter2);

        System.out.println("\nPENGUJIAN 2: LAPORAN DETAIL + JSON");

        service2.processReport(dataKos);

        System.out.println("\n==================================");
        System.out.println("PENGUJIAN MATERI 3 SELESAI");
        System.out.println("==================================");
    }
}