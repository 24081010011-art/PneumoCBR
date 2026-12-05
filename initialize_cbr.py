from database.db import init_db
from models.cbr_engine import initialize_case_base


print("=" * 45)
print("INISIALISASI BASIS KASUS PNEUMOCBR")
print("=" * 45)

# Memastikan database tersedia
init_db()

# Memasukkan data training ke basis kasus
result = initialize_case_base()

print(f"Total Dataset   : {result['total_dataset']}")
print(f"Data Training   : {result['total_training']}")
print(f"Data Testing    : {result['total_testing']}")
print(f"Kasus Dimasukkan: {result['inserted']}")

print("=" * 45)
print("INITIAL CASE BASE BERHASIL DIBUAT")
print("=" * 45)