package printer;

import interfaces.ReceiptPrinter;

public class ConsoleReceiptPrinter implements ReceiptPrinter {

    @Override
    public void print(String receipt) {
        System.out.println("\n===== BUKTI PEMBAYARAN KOS =====");
        System.out.println(receipt);
        System.out.println("================================");
    }
}