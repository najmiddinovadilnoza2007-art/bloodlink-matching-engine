"""Generates all test data ourselves (no public dataset)."""
import random
from datetime import date, timedelta
from graph import Graph
from engine import Engine, Donor, Hospital, BLOOD_TYPES

MALE = ["Jasur", "Bobur", "Aziz", "Timur", "Sardor", "Otabek", "Rustam", "Akmal", "Farhod", "Murod",
        "Javlon", "Sherzod", "Ulugbek", "Bekzod", "Eldor", "Jahongir", "Abbos", "Hamid", "Islom", "Doniyor",
        "Behzod", "Shaxzod", "Anvar", "Sanjar", "Alisher"]
FEMALE = ["Malika", "Nodira", "Sevara", "Madina", "Zilola", "Gulnora", "Nigora", "Shahlo", "Laylo", "Kamola",
          "Feruza", "Mohira", "Barno", "Nargiza", "Umida", "Sitora", "Munisa", "Zarina", "Aziza", "Lola",
          "Muhayyo", "Gulchehra", "Rayhona", "Mavluda", "Nilufar"]
# male surnames; the female form is the same + "a" (Karimov -> Karimova)
SURNAMES = ["Karimov", "Rahimov", "Yusupov", "Aliyev", "Tursunov", "Saidov", "Abdullayev", "Nazarov", "Ergashev",
            "Umarov", "Normatov", "Ismoilov", "Qodirov", "Hasanov", "Mirzayev", "Sobirov", "Xolmatov", "Rashidov",
            "Ochilov", "Botirov", "Jalilov", "Mahmudov", "Qosimov", "Sharipov", "Tojiyev", "Valiyev", "Zokirov",
            "Nurmatov", "Orifov", "Haydarov", "Komilov", "Salimov", "Yoqubov", "Ibragimov", "Mamatov", "Azimov",
            "Rustamov", "Davronov", "Sultonov", "Fayzullayev"]


def random_name(rng):
    """First name + middle initial + surname; the surname matches the gender of the first name."""
    surname = rng.choice(SURNAMES)
    initial = rng.choice("ABDEFGHIJKLMNOQRSTUXYZ")
    if rng.random() < 0.5:
        return f"{rng.choice(MALE)} {initial}. {surname}"
    return f"{rng.choice(FEMALE)} {initial}. {surname}a"
HOSPITALS = ["City Hospital", "Central Clinic", "Children Hospital", "Red Crescent", "Medline", "Shifo Center",
             "Republican Hospital", "Mother and Child", "Cardio Center", "Emergency Hospital"]
BLOOD_WEIGHTS = {"O+": 38, "A+": 34, "B+": 9, "O-": 7, "A-": 6, "AB+": 3, "B-": 2, "AB-": 1}


def random_graph(n, rng, extra_per_vertex=1.0):
    """Random connected map: a random spanning tree plus extra roads. Road time 1..30 min."""
    g = Graph(n)
    for i in range(1, n):
        g.add_edge(i, rng.randrange(i), rng.randint(1, 30))
    for _ in range(int(extra_per_vertex * n)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            g.add_edge(u, v, rng.randint(1, 30))
    return g


def make_engine(n_donors=10_000, n_hospitals=50, n_locations=2_000, n_requests=1_000, seed=1, today=None):
    rng = random.Random(seed)
    today = today or date.today()
    eng = Engine(random_graph(n_locations, rng))
    for i in range(1, n_hospitals + 1):
        eng.add_hospital(Hospital(i, f"{rng.choice(HOSPITALS)} {i}", f"+99871{i:07d}", rng.randrange(n_locations)))
    types, weights = list(BLOOD_WEIGHTS), list(BLOOD_WEIGHTS.values())
    for i in range(1, n_donors + 1):
        last = None if rng.random() < 0.3 else today - timedelta(days=rng.randint(1, 400))
        eng.add_donor(Donor(i, random_name(rng), f"+99890{i:07d}",
                            rng.choices(types, weights)[0], rng.randrange(n_locations), last))
    for _ in range(n_requests):
        eng.add_request(rng.randint(1, n_hospitals), rng.choice(BLOOD_TYPES), rng.randint(1, 5))
    return eng
