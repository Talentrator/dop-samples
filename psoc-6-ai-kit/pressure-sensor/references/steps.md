1. Set up I2C to the DPS368 and check its product ID.
2. Read the calibration coefficients. They are signed and packed in 12, 16 and 20 bits: extend the sign.
3. Start pressure and temperature measurements with a known oversampling, and use its scale factor.
4. Apply the datasheet's compensation formula. It gives pascals: divide by 100 for hectopascals.
5. Print each reading in the form the prompt asks for.
