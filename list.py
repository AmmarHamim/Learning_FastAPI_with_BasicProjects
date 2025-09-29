zoo = ["a","b","c","d","e"]
print(zoo)
print(type(zoo))
# zoo.remove("c")
del zoo[3]
zoo.append("f")
del zoo[0]
print(zoo)
# for i in range (3):
#     print(zoo[i])

print(zoo[:3])