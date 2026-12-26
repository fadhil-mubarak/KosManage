package reporting;

import interfaces.IReportGenerator;

public class SummaryReportGenerator implements IReportGenerator {

    @Override
    public String generate(String data) {
        return "===== LAPORAN RINGKAS KOSMANAGE =====\n"
                + data
                + "\n====================================";
    }
}