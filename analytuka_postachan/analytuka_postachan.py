import pandas as pd
import matplotlib.pyplot as plt
import argparse

df = pd.read_csv("/Users/new/Desktop/IT_Step/python/analytuka_postachan/supplies.csv")
print(df)

print(df.columns)

# завдання 2
print('avg price = ', df['price_per_unit'].mean())
print('median of quantity = ', df['quantity'].median()) 
print('standard deviation of price = ', df['price_per_unit'].std()) 


# 3 завдання 
print('max income: ' , (df['quantity'] * df['price_per_unit']).max())
print(df.groupby('category')['quantity'].sum())
# df[df['quantity'] < 100].to_csv('low_supply.csv', index=False)


# 4 завдання 
df['total_price'] = (df['quantity'] * df['price_per_unit'])

# 5 завдання 
print(df['quantity'].sort_values().head(3))
print(df)

# 6 завдання
best = df.groupby('supplier')['total_price'].sum().idxmax()

df[df['quantity'] < 100].to_csv('low_supply.csv', index=False)

with open('report.txt', 'w', encoding='utf-8') as f:

    f.write(f"Середня кількість: {df['quantity'].mean():.2f}\n")
    f.write(f"Середня ціна за одиницю: {df['price_per_unit'].mean():.2f}\n")
    f.write(f"Постачальник з найбільшим прибутком: {best}\n")
    f.write("Файл з дефіцитними поставками: low_supply.csv\n")

# 7 завдання
df.groupby('category')['quantity'].sum().plot(kind='bar')
plt.title('Кількість препаратів за категоріями')
plt.ylabel('Кількість')
plt.tight_layout()
plt.savefig('categories.png')
plt.show()

# 8 завдання
parser = argparse.ArgumentParser()
parser.add_argument('csv', nargs='?', default='/Users/new/Desktop/IT_Step/python/analytuka_postachan/supplies.csv')
args = parser.parse_args()
