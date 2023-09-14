import pandas as pd
import matplotlib.pyplot as plt

# Sample DataFrame
data = {
    'Category': ['A', 'B', 'A', 'B', 'A', 'B'],
    'Value': [10, 15, 12, 8, 14, 9]
}

df = pd.DataFrame(data)

print(df)

# Pivot the DataFrame to create grouped data
pivot_df = df.pivot(columns=None, values='Value')

# Plot the grouped bar chart
ax = pivot_df.plot(kind='bar', figsize=(8, 6))

# Set labels and title
ax.set_xlabel('Category')
ax.set_ylabel('Value')
ax.set_title('Grouped Bar Chart')

# Show the plot
plt.tight_layout()
plt.show()
