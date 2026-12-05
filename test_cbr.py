from models.cbr_engine import calculate_similarity


# ==========================================
# DATA PASIEN BARU
# ==========================================

pasien_baru = {
    "age": 30,
    "gender": "M",
    "temperature": 38.5,
    "oxygen_saturation": 92,
    "Cough": "Wet",
    "Fever": "High",
    "Shortness_of_breath": "Moderate",
    "Chest_pain": "Mild",
    "Fatigue": "Moderate",
    "Confusion": "No",
    "Crackles": "Yes",
    "Sputum_color": "Yellow"
}


# ==========================================
# DATA KASUS LAMA
# ==========================================

kasus_lama = {
    "age": 35,
    "gender": "M",
    "temperature": 38.0,
    "oxygen_saturation": 94,
    "Cough": "Wet",
    "Fever": "High",
    "Shortness_of_breath": "Moderate",
    "Chest_pain": "Mild",
    "Fatigue": "Moderate",
    "Confusion": "No",
    "Crackles": "Yes",
    "Sputum_color": "Yellow"
}


# ==========================================
# UJI KEMIRIPAN
# ==========================================

hasil = calculate_similarity(
    pasien_baru,
    kasus_lama
)

print("=" * 45)
print("PENGUJIAN RETRIEVE CBR")
print("=" * 45)

print(f"Kemiripan kasus: {hasil:.2f}%")

if hasil >= 80:
    print("Hasil: Kasus sangat mirip")

elif hasil >= 60:
    print("Hasil: Kasus cukup mirip")

else:
    print("Hasil: Kasus kurang mirip")

print("=" * 45)