
package storage;

import interfaces.PaymentRepository;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;

public class FilePaymentRepository implements PaymentRepository {

    private final Path filePath = Path.of("payments.txt");

    @Override
    public void save(String data) {

        try {
            Files.writeString(
                filePath,
                data + System.lineSeparator(),
                StandardOpenOption.CREATE,
                StandardOpenOption.APPEND
            );

            System.out.println(
                "Pembayaran berhasil disimpan ke payments.txt"
            );

        } catch (IOException error) {
            throw new RuntimeException(
                "Gagal menyimpan pembayaran: " + error.getMessage(),
                error
            );
        }
    }
}
