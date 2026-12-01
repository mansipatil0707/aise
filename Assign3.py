import pandas as pd

data = pd.read_excel("Bouyes_dataset.xlsx")

print(data)


total = len(data)


count_A = len(data[data["Y"] == "A"])
count_B = len(data[data["Y"] == "B"])
count_C = len(data[data["Y"] == "C"])

P_A = count_A / total
P_B = count_B / total
P_C = count_C / total

print("\nP(A) =", P_A)
print("P(B) =", P_B)
print("P(C) =", P_C)

x1 = input("Enter x1 (yes/no): ")
x2 = int(input("Enter x2 (0/1): "))
x3 = input("Enter x3 (T/F): ")

A = P_A
A = A * len(data[(data["Y"] == "A") & (data["x1"] == x1)]) / count_A
A = A * len(data[(data["Y"] == "A") & (data["x2"] == x2)]) / count_A
A = A * len(data[(data["Y"] == "A") & (data["x3"] == x3)]) / count_A

B = P_B
B = B * len(data[(data["Y"] == "B") & (data["x1"] == x1)]) / count_B
B = B * len(data[(data["Y"] == "B") & (data["x2"] == x2)]) / count_B
B = B * len(data[(data["Y"] == "B") & (data["x3"] == x3)]) / count_B

C = P_C
C = C * len(data[(data["Y"] == "C") & (data["x1"] == x1)]) / count_C
C = C * len(data[(data["Y"] == "C") & (data["x2"] == x2)]) / count_C
C = C * len(data[(data["Y"] == "C") & (data["x3"] == x3)]) / count_C

print("\nProbability of A =", A)
print("Probability of B =", B)
print("Probability of C =", C)

if A > B and A > C:
    print("Predicted Class = A")
elif B > A and B > C:
    print("Predicted Class = B")
else:
    print("Predicted Class = C")