my_vehicle = {
    "model": "Ford",
    "make": "Explorer",
    "year": 2018,
    "mileage": 40000
}

for key in my_vehicle:
    print(key,':',my_vehicle[key])

vehicle2=my_vehicle.copy()
vehicle2["tire"]=4
for key,val in vehicle2.items():
    print(key,":",val)

del vehicle2["mileage"]
print(vehicle2)
for key,val in vehicle2.items():
    print(key,":",val)

print(vehicle2.keys())