
package tax;

import interfaces.TaxCalculator;

public class NoTaxCalculator implements TaxCalculator {

    @Override
    public double calculate(double amount) {
        return 0;
    }
}
