package processor;

import interfaces.PaymentRepository;
import interfaces.ReceiptPrinter;
import interfaces.TaxCalculator;

public class PaymentProcessor {

    private PaymentRepository repository;
    private ReceiptPrinter printer;
    private TaxCalculator taxCalculator;

    public PaymentProcessor(
        PaymentRepository repository,
        ReceiptPrinter printer,
        TaxCalculator taxCalculator
    ) {
        this.repository = repository;
        this.printer = printer;
        this.taxCalculator = taxCalculator;
    }

    public void processPayment(String nama, double amount) {

        double tax = taxCalculator.calculate(amount);
        double total = amount + tax;

        String data = "Penghuni: " + nama
                + ", Pembayaran: Rp" + amount
                + ", Pajak: Rp" + tax
                + ", Total: Rp" + total;

        repository.save(data);
        printer.print(data);
    }
}