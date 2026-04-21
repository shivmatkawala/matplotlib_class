# Imports of required packages.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# provide the path of datasource
WORKBOOK_PATH = "employee_data_workbook.xlsx"


# Read every sheet in the workbook at once.
# pandas returns a dictionary: {sheet_name: DataFrame}
all_tables = pd.read_excel(WORKBOOK_PATH, sheet_name=None, engine="openpyxl")


# Create one DataFrame per sheet so each table is easy to access directly.
employees_df = all_tables["Employees"]
salaries_df = all_tables["Salaries"]
attendance_df = all_tables["Attendance"]
performance_df = all_tables["Performance"]


# Merge all sheet-level tables into one master employee DataFrame.
# EmployeeID is the common key available in every sheet.
master_df = (
    employees_df.merge(salaries_df, on="EmployeeID", how="left")
    .merge(attendance_df, on="EmployeeID", how="left")
    .merge(performance_df, on="EmployeeID", how="left")
)


# print("Loaded tables from workbook:\n")

# for sheet_name, df in all_tables.items():
#     print(f"{sheet_name}: {df.shape[0]} rows x {df.shape[1]} columns")
#     print(df.head())
#     print("-" * 60)


# print("Master employee DataFrame:\n")
# print(f"master_df: {master_df.shape[0]} rows x {master_df.shape[1]} columns")
# print(master_df.head())

# Feature Engineering

master_df["Experience"] = (pd.Timestamp.today() - pd.to_datetime(master_df["JoinDate"])).dt.days // 365


master_df["SalaryBand"] = pd.cut(master_df["TotalSalary"],
                         bins=[0, 500000, 1000000, 2000000],
                         labels=["Low", "Medium", "High"])

master_df["AttendanceRate"] = master_df["DaysPresent"] / (master_df["DaysPresent"] + master_df["DaysAbsent"])
# print(master_df)

#Aggregations & Group Transformations
    # 1) Avg salary by department

print(master_df.groupby("Department")["TotalSalary"].mean())

    # 2) Performance by role
print(master_df.groupby("Role")["Rating"].mean())

    # 3) Pivot Table
print(pd.pivot_table(master_df,
               values="TotalSalary",
               index="Department",
               columns="Role",
               aggfunc="mean"))

# Storing Combined data in excel file 
master_df.to_excel('combined_employee_data.xlsx')

# -----------------------------
# FINAL DASHBOARD (6 TYPES)
# -----------------------------

fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle("Employee Analytics Dashboard", fontsize=18)

# -----------------------------
# 1) Vertical Bar Chart
# Avg Salary by Department
# -----------------------------
dept_salary = master_df.groupby("Department")["TotalSalary"].mean()
axes[0, 0].bar(dept_salary.index, dept_salary.values)
axes[0, 0].set_title("Avg Salary by Department")
axes[0, 0].tick_params(axis='x', rotation=45)


# -----------------------------
# 2) Horizontal Bar Chart
# Performance by Role
# -----------------------------
role_perf = master_df.groupby("Role")["Rating"].mean().sort_values()
axes[0, 1].barh(role_perf.index, role_perf.values)
axes[0, 1].set_title("Performance by Role")


# -----------------------------
# 3) Pie Chart
# Salary Band Distribution
# -----------------------------
salary_band_counts = master_df["SalaryBand"].value_counts()
axes[0, 2].pie(salary_band_counts.values,
               labels=salary_band_counts.index,
               autopct='%1.1f%%')
axes[0, 2].set_title("Salary Band Distribution")


# -----------------------------
# 4) Histogram
# Salary Distribution
# -----------------------------
axes[1, 0].hist(master_df["TotalSalary"], bins=20)
axes[1, 0].set_title("Salary Distribution")


# -----------------------------
# 5) Scatter Plot
# Experience vs Salary
# -----------------------------
axes[1, 1].scatter(master_df["Experience"], master_df["TotalSalary"])
axes[1, 1].set_title("Experience vs Salary")
axes[1, 1].set_xlabel("Experience (Years)")
axes[1, 1].set_ylabel("Salary")


# -----------------------------
# 6) KPI CARD (Text Panel)
# -----------------------------
axes[1, 2].axis('off')  # Hide axes

total_employees = master_df["EmployeeID"].nunique()
avg_salary = master_df["TotalSalary"].mean()
avg_attendance = master_df["AttendanceRate"].mean()
avg_rating = master_df["Rating"].mean()

kpi_text = f"""
Total Employees: {total_employees}

Avg Salary: ₹{avg_salary:,.0f}

Avg Attendance: {avg_attendance:.2%}

Avg Rating: {avg_rating:.2f}
"""

axes[1, 2].text(0.1, 0.5, kpi_text, fontsize=12, verticalalignment='center')
axes[1, 2].set_title("Key Metrics")


# Layout fix
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()

