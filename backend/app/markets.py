from sqlalchemy.orm import Session
from app.models.entities import Market
SEED=[
("Dambulla Dedicated Economic Centre","Matale","Central",7.8607,80.6511),
("Manning Market","Colombo","Western",6.9344,79.8500),
("Pettah Wholesale Market","Colombo","Western",6.9360,79.8505),
("Narahenpita Economic Centre","Colombo","Western",6.8960,79.8780),
("Kandy Central Market","Kandy","Central",7.2906,80.6337),
("Kurunegala Market","Kurunegala","North Western",7.4863,80.3623),
("Thambuththegama Economic Centre","Anuradhapura","North Central",8.1540,80.3010),
("Meegoda Economic Centre","Colombo","Western",6.8410,80.0610),
("Welisara Economic Centre","Gampaha","Western",7.0280,79.8960),
("Peliyagoda Market", "Gampaha", "Western", 6.9600, 79.8800),
("Veyangoda Economic Centre", "Gampaha", "Western", 7.1560, 80.0570),
("Keppetipola Economic Centre", "Badulla", "Uva", 6.8500, 80.9160),
("Nuwaraeliya Economic Centre", "Nuwara Eliya", "Central", 6.9497, 80.7891),
("Bandarawela Economic Centre", "Badulla", "Uva", 6.8290, 80.9880),
("Norochchole", "Puttalam", "North Western", 8.0330, 79.7160),
("Galle Market","Galle","Southern",6.0329,80.2168)]

def seed(db):
    existing_names = {
        name.strip().casefold()
        for (name,) in db.query(Market.name).all()
    }

    added = 0

    for n, d, r, lat, lon in SEED:
        if n.strip().casefold() not in existing_names:
            db.add(
                Market(
                    name=n,
                    district=d,
                    region=r,
                    latitude=lat,
                    longitude=lon,
                    active=True
                )
            )
            existing_names.add(n.strip().casefold())
            added += 1

    db.commit()
    print(f"Markets added: {added}")
    print(f"Total markets: {db.query(Market).count()}")


def all_markets(db):
    return db.query(Market).filter(Market.active == True).all()
