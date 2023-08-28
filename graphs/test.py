import pandas as pd
import matplotlib.pyplot as plt

data = {
    'gender': ['Male', 'Female', 'Male', 'Female'],
    'age': ['Young', 'Young', 'Old', 'Old'],
    'value': [10, 20, 15, 25]
}

df = pd.DataFrame(data)

# Grouping data by gender and age
grouped_gender_age = df.groupby(['gender', 'age']).sum()

# Aggregating data by gender only
grouped_gender = df.groupby('gender').sum()

# Calculating sizes and labels for the inner and outer pie charts
outer_sizes = []
outer_labels = []
inner_sizes = grouped_gender['value'].tolist()
inner_labels = grouped_gender.index.tolist()

for gender in inner_labels:
    outer_sizes.extend(grouped_gender_age.loc[gender]['value'].tolist())
    outer_labels.extend(grouped_gender_age.loc[gender].index.tolist())

# Define colors for each gender and age group
gender_colors = {'Male': 'blue', 'Female': 'pink'}
age_colors = {'Young': 'lightgreen', 'Old': 'orange'}

# Create a figure and a set of subplots
fig, ax = plt.subplots()

# Outer pie chart (larger circle) discriminated by both gender and age with lines
outer_pie, _ = ax.pie(
    outer_sizes, 
    labels=outer_labels, 
    startangle=90, 
    radius=1, 
    colors=[gender_colors[gender] for gender, age in grouped_gender_age.index],  # Use gender_colors for outer slices
    wedgeprops=dict(edgecolor='k', linewidth=1)  # Adding black lines between the layers
)

# Inner pie chart (smaller circle) with lines, adjusted startangle
inner_pie, _ = ax.pie(
    inner_sizes, 
    labels=inner_labels, 
    startangle=90,
    radius=0.7,
    colors=[gender_colors[gender] for gender in inner_labels],
    wedgeprops=dict(edgecolor='k', linewidth=1)  # Adding black lines within the inner pie chart
)

# Equal aspect ratio ensures that pie is drawn as a circle
ax.axis('equal')  

plt.title('Two-Layered Nested Pie Chart with Lines and Adjusted Inner Slice')
plt.show()
