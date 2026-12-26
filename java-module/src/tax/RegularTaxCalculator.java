package tax;

import interfaces.TaxCalculator;

public class RegularTaxCalculator implements TaxCalculator {

    @Override
    public double calculate(double amount) {
        return amount * 0.10;
    }
}