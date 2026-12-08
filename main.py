"""Text interface for BloodLink. Run: python main.py"""
from datetime import date
from engine import Donor, BLOOD_TYPES
from generator import make_engine

MENU = """
=== BloodLink ===
1) Take the most urgent request and show best donors
2) Add a blood request
3) Add a donor
4) Delete a donor
5) Find a donor by ID or phone
6) Search names by prefix
0) Exit
> """


def show_donor(d):
    last = d.last_donation.isoformat() if d.last_donation else "never"
    return f"#{d.id} {d.name} | {d.blood} | {d.phone} | location {d.location} | last donation: {last}"


def ask_int(text):
    try:
        return int(input(text).strip())
    except ValueError:
        print("Please enter a number.")
        return None


def main():
    print("Generating data (10,000 donors, 50 hospitals, 1,000 requests, 2,000 locations)...")
    eng = make_engine()
    print("Ready.")
    next_id = 10_001
    while True:
        try:
            choice = input(MENU).strip()
        except EOFError:
            break
        if choice == "0":
            break
        elif choice == "1":
            r = eng.next_request()
            if r is None:
                print("No open requests.")
                continue
            h = eng.hospitals.get(r.hospital_id)
            print(f"Request #{r.id}: {r.blood}, urgency {r.urgency}, hospital {h.name} (location {h.location})")
            res = eng.match(r, k=5)
            if not res:
                print("No eligible donor found.")
            for t, d in res:
                print(f"  {t:3d} min  {show_donor(d)}")
        elif choice == "2":
            hid, blood, urg = ask_int("Hospital ID (1-50): "), input("Blood type: ").strip().upper(), ask_int("Urgency (1 = most urgent ... 5): ")
            try:
                r = eng.add_request(hid, blood, urg)
                print(f"Added request #{r.id}.")
            except ValueError as e:
                print("Error:", e)
        elif choice == "3":
            name, phone = input("Name: ").strip(), input("Phone: ").strip()
            blood, loc = input(f"Blood type {BLOOD_TYPES}: ").strip().upper(), ask_int("Location (0-1999): ")
            last = input("Last donation (YYYY-MM-DD, empty = never): ").strip()
            try:
                d = Donor(next_id, name, phone, blood, loc, date.fromisoformat(last) if last else None)
                eng.add_donor(d)
                print(f"Added donor #{next_id}.")
                next_id += 1
            except ValueError as e:
                print("Error:", e)
        elif choice == "4":
            did = ask_int("Donor ID: ")
            print("Deleted." if did is not None and eng.delete_donor(did) else "No such donor.")
        elif choice == "5":
            q = input("ID or phone: ").strip()
            d = eng.find_donor(int(q)) if q.isdigit() and len(q) < 9 else eng.find_donor_by_phone(q)
            print(show_donor(d) if d else "Not found.")
        elif choice == "6":
            p = input("Prefix: ").strip()
            donors, hospitals = eng.search_names(p)
            print(f"{len(donors)} donors, {len(hospitals)} hospitals match.")
            for n, i in hospitals[:10]:
                print(f"  hospital #{i} {n}")
            for n, i in donors[:10]:
                print(f"  donor #{i} {n}")
        else:
            print("Unknown option.")


if __name__ == "__main__":
    main()
