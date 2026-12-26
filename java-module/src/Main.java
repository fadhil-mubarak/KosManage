
import java.util.Scanner;

import processor.PaymentProcessor;
import printer.ConsoleReceiptPrinter;
import storage.FilePaymentRepository;

import interfaces.TaxCalculator;
import tax.RegularTaxCalculator;
import tax.StudentTaxCalculator;
import tax.NoTaxCalculator;

public class Main {

    public static void main(String[] args) {

        Scanner input = new Scanner(System.in);

        // Repository menyimpan pembayaran ke file
        FilePaymentRepository repository =
                new FilePaymentRepository();

        ConsoleReceiptPrinter printer =
                new ConsoleReceiptPrinter();

        System.out.println("===== KOSMANAGE =====");
        System.out.println("INPUT PEMBAYARAN KOS");

        System.out.print("Nama penghuni: ");
        String nama = input.nextLine();

        System.out.print("Jumlah pembayaran: Rp");
        double jumlah = input.nextDouble();

        System.out.println("\nPILIH KALKULATOR PAJAK");
        System.out.println("1. Pajak Reguler (10%)");
        System.out.println("2. Pajak Pelajar (5%)");
        System.out.println("3. Tanpa Pajak (0%)");

        System.out.print("Pilihan: ");
        int pilihan = input.nextInt();

        // Menggunakan interface sebagai tipe abstraksi
        TaxCalculator taxCalculator;

        switch (pilihan) {
            case 1:
                taxCalculator = new RegularTaxCalculator();
                break;

            case 2:
                taxCalculator = new StudentTaxCalculator();
                break;

            case 3:
                taxCalculator = new NoTaxCalculator();
                break;

            default:
                System.out.println("Pilihan tidak valid.");
                input.close();
                return;
        }

        // Dependency Injection
        PaymentProcessor processor = new PaymentProcessor(
                repository,
                printer,
                taxCalculator
        );

        // Memproses pembayaran
        processor.processPayment(nama, jumlah);

        input.close();
    }
}
