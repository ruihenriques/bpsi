import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from plot import Regressor

rng = np.random.default_rng()
x = list(range(2019, 2023))
y = [4515067, 4583739, 4965794, 5258628]
regressor = Regressor(x, y)
print(f"R-squared: {regressor.get_r_squared()}")
print(f"Slope p-value: {regressor.get_slope_p_value()}")
print(f"Slope confidence interval: {regressor.get_slope_confidence_interval(0.99)}")
plt.plot(x, y, 'o', label='original data')
plt.plot(x, regressor.get_intercept() + regressor.get_slope() * x, 'r', label='fitted line')
plt.legend()
plt.show()