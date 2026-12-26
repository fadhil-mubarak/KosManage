package storage;

import interfaces.PaymentRepository;

public class ConsolePaymentRepository implements PaymentRepository {

    @Override
    public void save(String data) {
        System.out.println("Pembayaran berhasil disimpan: " + data);
    }
}