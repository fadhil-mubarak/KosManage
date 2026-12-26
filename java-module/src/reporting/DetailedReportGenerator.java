package reporting;

import interfaces.IReportGenerator;

public class DetailedReportGenerator implements IReportGenerator {

    @Override
    public String generate(String data) {
        return "===== LAPORAN DETAIL KOSMANAGE =====\n"
                + "Detail informasi:\n"
                + data
                + "\nWaktu pembuatan: "
                + java.time.LocalDateTime.now()
                + "\n===================================";
    }
}
