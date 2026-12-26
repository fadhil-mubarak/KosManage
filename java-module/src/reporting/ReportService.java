package reporting;

import interfaces.IReportGenerator;
import interfaces.IDataExporter;

public class ReportService {

    private final IReportGenerator reportGenerator;
    private final IDataExporter dataExporter;

    // Constructor Injection
    public ReportService(
            IReportGenerator reportGenerator,
            IDataExporter dataExporter
    ) {
        this.reportGenerator = reportGenerator;
        this.dataExporter = dataExporter;
    }

    public void processReport(String data) {

        String report = reportGenerator.generate(data);

        System.out.println("\n" + report);

        dataExporter.export(report);
    }
}