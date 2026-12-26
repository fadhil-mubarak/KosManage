
package tax;

import interfaces.TaxCalculator;

public class StudentTaxCalculator implements TaxCalculator {

    @Override
    public double calculate(double amount) {
        return amount * 0.05;
    }
}
