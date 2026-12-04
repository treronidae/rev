"""
  topic   - category label
  text    - the question (scenario questions keep their "(Scenario)" prefix)
  options - dict of letter -> option text (A-D)
  answer  - the correct letter
  why     - why the correct answer is right
  wrong   - dict of letter -> why that specific wrong choice is incorrect
  goodluck cheating :) (instead google the questions)
  """

import base64
import hashlib
import json
import zlib
from dataclasses import dataclass
from functools import lru_cache

_SALT = b"415be68c9504491d4ccfd824056bd744"


def _keystream(text, size):
    key = hashlib.sha256(_SALT + text.encode("utf-8")).digest()
    out = bytearray()
    counter = 0
    while len(out) < size:
        out += hashlib.sha256(key + counter.to_bytes(4, "big")).digest()
        counter += 1
    return bytes(out[:size])


def _xor(data, text):
    return bytes(a ^ b for a, b in zip(data, _keystream(text, len(data))))


def seal(text, answer, why, wrong):
    payload = json.dumps({"a": answer, "y": why, "w": wrong}, ensure_ascii=False).encode("utf-8")
    return base64.b64encode(_xor(zlib.compress(payload, 9), text)).decode("ascii")


@lru_cache(maxsize=None)
def _open(text, sealed):
    raw = zlib.decompress(_xor(base64.b64decode(sealed), text))
    return json.loads(raw.decode("utf-8"))


@dataclass(frozen=True)
class Question:
    topic: str
    text: str
    options: dict
    sealed: str

    @property
    def answer(self):
        return _open(self.text, self.sealed)["a"]

    @property
    def why(self):
        return _open(self.text, self.sealed)["y"]

    @property
    def wrong(self):
        return _open(self.text, self.sealed)["w"]


def q(topic, text, opts, sealed):
    return Question(topic, text, dict(zip("ABCD", opts)), sealed)


FCS = "FCS"
ICT = "ICT"


QUESTIONS = [
    q(FCS,
      "(Scenario) A student cooked fried chicken. It looks golden brown and smells "
      "good, but when eaten, the outside is soggy and the inside is rubbery. What is "
      "the BEST analysis of the sensory problem?",
      ["The problem is in the color, because it is too brown.",
       "The problem is in the texture, because the chicken was not fried at the right "
       "temperature, causing soggy coating and rubbery meat.",
       "The problem is in the budget, because the chicken was expensive.",
       "The problem is cultural, because fried chicken is not Filipino."],
      "1NxRVMSdzozDE8czrbd/LUiKKmdYvbw7UXbgxSH2d0qqag2jyiIg+0/F4uJX3D8HBWscSr"
      "zkmhUFsHJOQcJBiRSgkQARumeOsnpzh7UdaW/cy1L1TO4Vq0mKIHXmzduBk8seNeStxzI6"
      "Hnw+uJV4ukUHHyeDo/AMHtXHo16FbHQs5sk7YY+8JkY5UdWSRDjjy9wD7Wq4ZYv1gVa6Uw"
      "jouYQusa2ZDywW74aBS8PXZz7nt9kbwzBne/d9GJAZJxtPS1xsXQMY+mCivid4aUqA5P3o"
      "lAHuDRGL5m9U2Nsd0/buU1AkKVVMMNtiq4ijgIOOmJriczNFNvJ8QxX2812PBFh2D/T4aq"
      "VUe8fiwR6l6p5RuzcGDYNMd8py6VePMLdGyxd7"),
    q(FCS,
      "(Scenario) A child wants to eat instant noodles everyday because it tastes "
      "delicious. His mother wants to serve him a vegetable soup with fish instead, but "
      "the child says it is not tasty. If you ANALYZE this based on NUTRITIONAL "
      "guideline, what should be the BEST decision?",
      ["Give the child instant noodles, because taste is more important than nutrition.",
       "Give the child vegetable soup with fish, because it provides protein, vitamins, "
       "and minerals needed for growth, while instant noodles are high in sodium and "
       "low in nutrients.",
       "Give the child both everyday.",
       "Do not give the child any food."],
      "X3mvpUKiJjgiGsUdC0StOuxlupXhLEe3UfSin0uMBpqIqUgP0wZNn+GlsYsDs3ICt1SzFr"
      "FVkKbiss35Kl3mghvKRmu+CZplnU7wMLimceJJ0IENzvKvaoVozSbH5zhEhrSsvAKB/TYA"
      "Q+hkVkSX+J4yoLJl+omxPEAM7VPIv2nPaWuRgiklkWvGJ59C9qLfCrtymgo7rwxvyy9gk6"
      "a0QJhq8GAyO/25mHRQf/rujDTbRFjw7pBedCTlLxPsU0TLRL+EChhwQeBI4ou3mLJxDOwc"
      "aLnpp0NVfKu5BgC7OOOWRPNkW1vmpmww7UggQSh3/vgBA8IrUjdQ5Y+h6+IDk2o6i5m2+5"
      "sB835Wj+mitR+fr+ezWxq8uYXztsyCgr7LQI7ot0by"),
    q(FCS,
      "(Scenario) A teenager's lunch consists of: White rice, fried hotdog, and soft "
      "drinks. Another teenager's lunch consists of: Brown rice, grilled chicken, "
      "steamed vegetables, and water. Which meal is nutritionally BETTER, and why?",
      ["First meal, because hotdog and soft drinks give more energy.",
       "Second meal, because it has a balance of carbohydrates, protein, vitamins, "
       "minerals, and water, while the first meal is high in fat, sugar, and sodium.",
       "Both are the same because they both have rice.",
       "First meal, because it is cheaper"],
      "gWfwvpgELgIHw3XpfdP5YWEISWSt6nRaCGuw+3r9hm4tGRYgJU2LVRsTjfwZIr1XARj9aN"
      "TROjiKiyPk21W1CBknDueHAVUNPjKaBONNcQV+Hc6MmwWiGWq1o/Ov9p2TdUwnQAnxMMR+"
      "yjy1OhtV03BNwT3aIUWU750X17jJD1LcpK0+W+xpLj76d7+lBFbZmJxs/mGu/Dv0a6Rm2W"
      "Xp93ntovzV2ooIUT7MBFWmuhYjp234uKI8oFtCSH/MGxgYuPDeR6WijdLtuDFFEWbCz+lx"
      "DJmzasS4AE8lwsMkf+PF+FD98EAAI8AfMAtUiQx34j6Cvc/q7+s1pebgYhAaq2VTNpsPkJ"
      "Fbx5wh73bZ0jor5uJU4Nd5bXZ0l7Mgl6pA3lClMg=="),
    q(FCS,
      "(Scenario) A mother has only P200 budget for lunch for her family of 5. In the "
      "market, she sees: Option A - 1 kilo of lechon (P350) Option B - 1 kilo of fish "
      "(P150) + vegetables (P50) = P200. Which option should she ANALYZE as the BEST "
      "food selection based on BUDGET guideline?",
      ["Option A, because lechon is more delicious even if it is over budget.",
       "Option B, because it fits the budget, is nutritious, and can feed the whole "
       "family without borrowing money.",
       "Option A, because she can borrow money to buy it.",
       "Option B, because fish is not delicious."],
      "+nbjldIBgmbCEBYsHDQKJcgoCKz5jVHH5J7jyrGHGR6oZfpXwwKMtgpmRKL6LvfrSujBCK"
      "FxiWu6WuwSaXpwa38zcskw24bAfgvqTrP6mWCQ7gh6KaKtWiaAaeCBFXLSrwY8rH154r6W"
      "K44YsYLmABg5n3lkSM1Q4QCTYyB90C79KiR63PgE1+76kyInV3E2xFfr0s8yIoeeExmuxP"
      "tbBblGXuVbq1PwWvjhhPipykHhV4KXwYLZhzXUIuzDSVevJYpbcIlnPKBz/BvCTrrUL8c3"
      "knu3YK0YhzGr15YKABR5Q/QJL/Inu/GBBDblChGWMLq/TCI5MY0NP1fULfdX8K1pvJzmdR"
      "5fDDtGx6k="),
    q(FCS,
      "Trays and shelves used to store clean equipment must be made of what type of "
      "material to prevent mold and bacteria?",
      ["Cheap, easily breakable plastic.",
       "Highly absorbent sponge material.",
       "Impervious, non-toxic, and corrosive-resistant materials.",
       "Rusty metal or untreated wood."],
      "3XxdBwwGybdQ0ocauHR1yRPdoSk/VmszllAWg9HUVGMEmuyltK6sQPwxRBltaD/hu7VMDq"
      "Vd1h1Bu0OYVVxBWgwvFVhPQ9d+z/fy1c+Li6w1HCkqyVbWiTTA5YRcUHPdq7K7gsv+JYoh"
      "Nu9g46ZanXW87hlryKm0kUWHh8sSGFZnvqez5U7uUM+NIPBV7fbszq4RwwPexmsPj2OfEf"
      "JLDpUDD9jL+hj+jlEhA+X/Y+NEt+2pg8itGhJHnnFoeEEbTfqcnp0kTP6YMKkmbDrqTVFj"
      "p2yBdiivAZQ4WYq2Xh/hSnHMF7kv8eQah4qYJdulY/Axa4Ih+2fpbAPaWJTbQHZdPWRvRq"
      "WR7g=="),
    q(FCS,
      "(Scenario) Chef Rosa is about to prepare chicken adobo. Before she starts "
      "cutting the chicken, she notices that the chopping board was just used to cut "
      "raw fish and was only wiped with a dry cloth. Her assistant says, \"Okay na yan, "
      "punasan lang natin ulit ng detergent.\" If you were to EVALUATE the assistant's "
      "suggestion, what is your BEST judgment?",
      ["Agree, because detergent is enough to remove fish smell.",
       "Agree, because wiping twice will make the board clean.",
       "Disagree, because the board must be washed with detergent, rinsed, and "
       "sanitized to prevent cross-contamination from raw fish to chicken.",
       "Disagree, because the board should be cleaned with an acid cleaner."],
      "f2z11xZGlKGRVkSRQwqUQMPycDpYVnof9goHVjWKnRjgVoSpRYrsxdBtu6QlYWFW1vVF2r"
      "onget2T+5YmLDVgncY2BlXkh/uMX+bm2oDxj5qlrzAdVXdrcZrtE3vnsl0ERMVlAFHrLfD"
      "jFmLcovELPqyYq1UdFZxczI9Mnru97CN5Ld42sKujACvuGdRoZHgYU6EpaOv/MPalyNDEE"
      "qbIGeDg6iISotkNYxs6Nase+xmEWaGgMC0cFGyhmfNy4n/WUP/EMwhoF39GMw58HEJUfaT"
      "C30pL9tEIYtamMGmch6AL/8iz0+UeafNoY46NLbmJ5BwsMTVArbK3QAHnPSknBGjHKLQTS"
      "Pt053nhJ/c0+zDd8TlRegc2XlXhrA8u5xEqrBN"),
    q(FCS,
      "Which napkin fold requires you to reach underneath the napkin to pull out hidden "
      "flaps and form the shape of a king's crown?",
      ["Bishop's Hat",
       "Sailing Boat",
       "Candle",
       "Pyramid"],
      "4FezBtX7y1gvlVvj4/CPBEdNzL22UrWMXvvnNTP7WsR0D8krqOBXywkIJHGpNeIrPsr3nu"
      "DeMsKMDwo8cVai65XpK7r9Cmnm3YAD7U2cIEZRurG067s53ELNURjSDQXo7K18MzmeVkKn"
      "nsFZaLC+q4YLpLCKcciQca7p2W91vcbVbpMkqJkrmcPkRnDmZbaK0a6rThVLsJjZCQXeN7"
      "eZ0Y7eksye2KRqLNCq88g8+tXd68UPRBsQR7Cvi7DJjz0rgKJeidCCLzSYBKkHnB3ft2bg"
      "6A86fiNR5TWJQmE="),
    q(FCS,
      "Which table napkin fold requires you to fold all four outer corners into the "
      "dead center of the cloth, flip it over, and do it again to form the petals of a "
      "flower?",
      ["Artichoke (Lotus)",
       "Bishop's Hat",
       "Pyramid",
       "Sailing Boat"],
      "ZMZrcHlFcGfJxUa78kqB+gUjZgzIcKB62bK/UL0Y2ue3aoXIUl3gW5tmpU41x7vWh+gVoE"
      "b27WGcI2KAFvBUt07nW5ob2/ceFTKkT9ZJUE8e8h7h3CYEJRkj2XNKKw9Thn0wQDN+ByRi"
      "twUOQt1qvjv9uMmaJI9fN6vcel9FmYQ7qPVyTfuOyc2CLOYo/fBsMl2tcRDN34CHP/4UQg"
      "0ZvF5QvhKIEzh6vUYtzQtGctmFIdgNxHnX+Gu/TQocvzyXSNtyf2AWb9MXH4SkWXgXER4t"
      "p5DnTQ=="),
    q(FCS,
      "During the 'Grand Banquet' performance test, what does it mean to \"speedrun\" the "
      "table setup?",
      ["To run around the dining hall as fast as possible.",
       "To execute all 7 napkin folds as fast as humanly possible from memory without "
       "making a single mistake.",
       "To wash the napkins quickly in the sink.",
       "To eat the banquet food before the timer runs out."],
      "fq17qVKmCEoo9ucdg5vowy2Q4ikmHS5DHZ9VwBHfbL48kSd1QQebeO4xhjKN4gLGLSo6Tr"
      "DhYokwkhQYAN5ccDT3P1Qv/iz5iYRAt+YreV9mdNsOicyzLtX++yIZt0KOXgt1ys/TLHlk"
      "szTpIuEavy9Rdz3fIz/5EttWyJQNaRiEbXCS8vxc6lK1sFlw1d5SzJ4Y9SJQ/avYE3WGo4"
      "syQHhsxqoytS60AZ5v0IcNBBVOr7fDl33tivcPyKV0L+k7Lj5A0CUG33sLZotMq1SZ9A=="),
    q(FCS,
      "When a consumer chooses to buy a bright red, crisp apple simply because it looks "
      "and smells fresh, which guideline of food selection is primarily guiding their "
      "choice?",
      ["Nutritional",
       "Sensory",
       "Sociological",
       "Budget"],
      "VxSf2nfKaIoKHmGRuh39Ihg2a8xCPcHE2XWRaWOSNM2Sz8vzAx8ajFntRpHbWGH4D70CEV"
      "4Btv9rlaCEqLcEaOCZxFnVNI1J3UybEyL3AvAukQMzmMEpz0HzxyRLgNrRn0lU1sizHVfz"
      "81aEbp+WV23XKVO0vsQeacjaDdYZUdX8tuPqzYu4CNGiDjUMe2BccqNMltG1MpAmv3yhV6"
      "D4iA4c6MzIEPw5l5Ziw539rMae474/mO09hisXNwgX7ZDEUpoGasxrJodHLwku7CMHazD6"),
    q(FCS,
      "What is the very first and most critical step in the 7-step sequence of food "
      "preparation to ensure pesticides and dirt are removed?",
      ["Measuring",
       "Peeling",
       "Washing",
       "Cooking"],
      "7kepmNoGHr+wPTceFbyC2kCj9l2KOL2moYeDEW1q3wclDCKIAS5baknlc5oqDhwCfWPg24"
      "4TI2VoSbgGz9onL3i/u7QQNEPPMSnlPmOQOcw9fQ78XfbLsmE7Se0VENZcepfocTxTiWxh"
      "4DMS+1V7NuFmyGcD+egmIwTpJbI5LcY7ZqdgU2HoFa0MX4AHJlfszzmR1wRyQf5ucPPr4+"
      "MZTtilqQpKwIwQSS+UhGS7cMd7h4/EUApsLz4i9Fo74xBZIGviEBY6oR2+5w=="),
    q(FCS,
      "Why is it scientifically important to cut and slice ingredients into uniform, "
      "equal-sized pieces?",
      ["It makes the food taste saltier.",
       "It facilitates even cooking so smaller pieces don't burn while larger pieces "
       "stay raw.",
       "It removes the need for seasoning.",
       "It cools down the food faster."],
      "2uSwf0GMPZzysHqht7fTTrSyrmZ6pn1z6uXC6uZxsdYWJ3kBVDoxxIWIFQn5sAUlPDoMo7"
      "aMeWKokwzu/CXqmr7yIy98A8cMe+rV2lvYe/xrCnJf61qplPIC0VQ987Xn6Tct5DzzGImc"
      "QdC14bXmapKBi20h87chhMwQbaYoDhZYhxlwzW+NNqd9UQi6NKEQBXC7+8yjiSNWgMOk88"
      "0zp3WO6IZY1FAdfCFFlXLgd2Wsot3BDmc9Gw=="),
    q(FCS,
      "Deep-fat frying and pan-frying use which specific cooking medium to transfer "
      "heat to the food?",
      ["Steam",
       "Water",
       "Air",
       "Fat"],
      "jaqEjxVq0/lb0SuQ4EF30fydWiNFVhd0RXau3RU11psVRKPLHJXL7LbDrJul6WBArxsA2s"
      "xgBNgujczZR6eU1000ZF8/10JQf5zjfV187WU/T7I5xMdgWi4rV44DbXSSp1zgGZXxHkZK"
      "kjrwwHEy0ONihmSG2VN6gCD7MazKwA+GeXwzQHw14/2vHv6JsZKH1A4ouYakuw=="),
    q(FCS,
      "Cooking is essentially the physics of Heat Transfer. Which principle of heat "
      "transfer involves heat moving through direct physical contact (like a hot pan "
      "touching a steak)?",
      ["Convection",
       "Conduction",
       "Radiation",
       "Induction"],
      "vlVpmDHryys3Aoq/3yqyv1GVelLD9UPKQFIIhYeOPsBtzEfwo9hVUIfmSp2+kPnG5iTvhj"
      "PN7paA3n6OQQQRBPYEsP4GUPMH1nnL3ZCPmfTXHnPvwHviflcplptUdmQ1NnkQ2MvY0Hbs"
      "ojua81MzHW6P8qp8o7Q7Ck5g/T7VfcKkdn6HjFO7lFXLEnPyC6GYLvUh71lxniqyTpX+X+"
      "WZ0k0D/J7DaJkiXH3VwK9yKFGOdVo8Yvdx7Qdnl7NBeQOXZ9V4TQ=="),
    q(FCS,
      "Which principle of heat transfer relies on currents of hot air or hot liquid "
      "rolling in a circular motion (like boiling water or a convection oven)?",
      ["Conduction",
       "Convection",
       "Radiation",
       "Friction"],
      "u+WJE0nSOlAjvzQPJlIjrVIFfaYzGQSIGHFnQof6+l4N/wYuL25Y3Pzo+WfBvdo1+hBVFA"
      "vOLlhDPjqYwGMCFd1h0naF7zOgRBca3dHJP7d4rqR1aQlWL3hPsWwBOYh8gP1jYLfG3Cf5"
      "kGhFgrgSSVnGN6/rV0lA2jVHYvawNCiKYD63jauL/eQ/5FDxvWjAx3YAjezUvMwU/JCqBr"
      "YHxVEPfa/E6Nac2utPa5dISL/2UcKKIw=="),
    q(FCS,
      "Which 'Combination' cooking method requires you to first sauté the meat in fat "
      "to brown it, and then simmer it in a small amount of liquid in a covered pot?",
      ["Broiling",
       "Frying",
       "Braising",
       "Steaming"],
      "Muo18RJPIvgazFBP67r0gg9M/cn5Z/2NvTohfpbSYW3n7IEvZ6uYL+jZ6RoWo60bK1A2IP"
      "sHx0kCCPDDHMXj1jGwcPFjtxnoJDMFm1yo8vwoGoHf5ZM6VMR14kZ0+G4brAOwDdTfPfro"
      "nw8N7FCdhyS+8Te63h7cyiOXl+ZFx9FkrywCFwewTI6HnDJU/YmU9wg6zqzmPizyyvIg5g"
      "5z+fID/XpSoOw5B20qHLQIjy2X8bg3XuXnsQ=="),
    q(FCS,
      "(Scenario) Two dishes were served in a food tasting. Dish A looks very beautiful "
      "and colorful but tastes bland and has a soft, soggy texture. Dish B looks simple "
      "and plain but smells appetizing, tastes flavorful, and has a crispy texture. If "
      "you ANALYZE the two dishes based on SENSORY guideline, which is the better food "
      "selection?",
      ["Dish A, because appearance is the most important sensory factor.",
       "Dish B, because sensory includes taste, smell, and texture, not just "
       "appearance. A food can look good but fail in taste and texture.",
       "Dish A, because colorful food is always more nutritious.",
       "Both are equal because they both have food."],
      "Gr0obUm5g6ZMUD15DUm2NFVFfbQ9IbLsDqRSmD27LYVeonwhbsCDbStHsk/an7tAN1FuzH"
      "SRMgE0SII7aFJFpnwDqW1xNJJTH1OlQYxQBZOT5lpTaJui8pUEIHFtJwYcbsGg9eRkCy6a"
      "2dVEime1NpPixvi7Q1OfsE/Yohe25e2SWBE5f7RYbKRHPSZskgBdG+O+W8A8/XwqpxzTAB"
      "gZTnY9yGML+UYf3etuDywfDFvOGrVQjh/xLSoNKipuCaPdb2ZpkuQvHGEXWutBIpXZDBcm"
      "hfg9+5BUciPvdrFbtg=="),
    q(FCS,
      "(Scenario) You are preparing sandwiches for a school feeding program. You need "
      "to clean the table where you will place the bread. You have: Detergent, Solvent "
      "Cleaner, Acid Cleaner, and Abrasive Cleaner. Which cleaner is the MOST "
      "appropriate to use on a food contact surface, and why?",
      ["Solvent Cleaner, because it removes grease quickly.",
       "Acid Cleaner, because it kills bacteria effectively.",
       "Abrasive Cleaner, because it removes all dirt.",
       "Detergent, because it is mild, safe, and can remove food dirt without leaving "
       "harmful chemical residue on a surface where food will be placed."],
      "Zg7xpcf2GKBfAgr1/u5HpYgZ+Y5s/NAV3EB1PRSl/4L4OBniLpx8khAmTdNSXFk1QxhmYK"
      "vyiOvW/pSsBIGyayCXPzSLFw/opT0ZhzPEOpsDjy40braPi4mHvdEwLcrKqglDavdO2Pz7"
      "ipSR3EOkj+ZJPSeJtGIS4mUhdMna/iq+/44jI2BUByOTWYinMj2Ub4RNeuFrf9gcFA5Z9v"
      "JikUj5p9hcRaMQNOBy3WC2Ld2PTSQJLWBLc+RHi9kcatUBGmYC3D7eAyOzKACq3NZ8apFb"
      "zPKvJRnWXghZfm0eLU7SlESA"),
    q(FCS,
      "(Scenario) After frying lumpia, the frying pan and stove are covered with thick "
      "oil and grease. A student suggests using an acid cleaner to remove the grease "
      "because acid is strong. How would you EVALUATE the student's suggestion?",
      ["Correct, because acid cleaner is the strongest cleaner for all dirt.",
       "Correct, because acid can dissolve oil easily.",
       "Incorrect, because acid cleaner is for mineral deposits and rust, not for "
       "grease. A solvent cleaner or hot water with detergent is better for removing "
       "oil and grease.",
       "Incorrect, because grease should be removed using an abrasive cleaner only."],
      "DvEqOe1UQBIQzKA8ERhf0oqnaTkPfYaOauWe6VwyY12AvL83oBxcENj8NQ1kSS/A1UZvsk"
      "4lTZq5M3VZK/tGnnTLLzPoWzBIrg4IyHotzwrMVnW8VOdYSLb20sZ5+st7LoV59ZdyQKqc"
      "ZkRcRw6mcJ5/+lr/90py365LP5BoWCpVmNJpmGVyc/kg587Q1tdJuw+XJBiTxhnAlTf9JZ"
      "TNDZBOZyXDX0SDtf9fOabFjWS26ii1tU2A25bAf2azsRVOAlcOM4BSfMtnVeBlWkUM0ynY"
      "/+zOGynnCRJrwO0jtImxq4S3atsRfeqwOvA="),
    q(FCS,
      "What is the ultimate purpose of performing Table Napkin Folding in a restaurant "
      "or dining hall?",
      ["To confuse the guests with complex puzzles.",
       "To make the waiters spend more time on their shifts.",
       "To add beauty, elegance, and an appealing atmosphere to the dining table.",
       "To hide difficult food stains on the plates."],
      "CYbYk1iEg3OI87t2XNQGT0zyRc0qrdPmbnVLJiZ9Njm8Bu3Yl18VjbS71qcUJRyUQQxpxj"
      "jKOA+SmK+c11ui+fNA6fGIPWrCt/BN1TaS1HxR/yGR12pcMQr37NNF95ZQvnmUaHLDkYdv"
      "HajVcYP01PqYCq0Cqpsx3h+ruMWF5Odkk3sFtg0H+A9OpgR7Y92TmFm1oReufPrzqV47x4"
      "1sKKiu/2ttlVbzIZN02JsqE7E9Zei3MYC+doG3Nw=="),
    q(FCS,
      "What is the standard size and shape of the fabric napkins used for the legendary "
      "folds taught in class?",
      ["12x12 inch rectangles",
       "18x18 inch squares",
       "24x10 inch triangles",
       "8x8 inch paper squares"],
      "tiWc0gP6CgVhWbO8n927oYtX/DKdDyKOfdHZtctc4sN6lUBVV15hvU3Jk0FkCXGESjHHnL"
      "h6a96EIxiKXvNnIRJxDwPF8J3imhygCXDa9s1Grg446zBSOPzk6W3bMsDpg05bmyFqVPA0"
      "+nDjz6ySG+FNB4Hy+1CVdeqziizjEk/M7AZpyUxGUCbS+rOEOOuXanJqOCZXCjEcetzp1Y"
      "wJvmF+3vGeIL/hfzcqzGAKfyjrJoH9Jjfb79xM"),
    q(FCS,
      "To create the 'Fan with Stand', you must apply tight accordion folds (1-inch "
      "thick). When do you STOP folding the accordion?",
      ["When you reach the very end of the cloth.",
       "When there is exactly 1/3 of the flat cloth remaining.",
       "When there is exactly half of the cloth remaining.",
       "After exactly two folds."],
      "usFCPdF9YOLQ+Bm3NKkzDxhEBlMNeeOJKjTZId90rp9/ISUvC8qsQLgHDz1l/UNUjWNPw3"
      "lEWytfUzmVn1J04KBZKM9WpY4JGYk44XzJajttU0uqeU+9PrvnXetAERd604ccxb4I2sQc"
      "/I4Z+GTt9deyRDm0iQiCxiMFJwm2TjctjYXKLE0vHjDd+9bgPi/B5QxRGnU7nORK+DqAYz"
      "fK7RkUb7yGuNzQ2rG6TStz2MCYFqffPfSfiMUq00321y9J4U3ooUvZ35St6O+Eg6CoFiU9"
      "39dEEQKvNOxc4K4="),
    q(FCS,
      "Just like weapons in a video game, what happens to kitchen tools (like French "
      "knives and cast-iron pans) every time they are used?",
      ["They gain more power and sharpness.",
       "They lose \"durability\" and will eventually rust or break if not properly "
       "maintained.",
       "They clean themselves automatically.",
       "They become immune to bacteria."],
      "a43vq/QIsWDxj5Sjp9NL3lOi3c9PYxd6a43cdIZk459MxZox/990DHeNAFugXIibibIct0"
      "Z5terTS6P5tBYbw+jWjERjQ98sqVS2Go5B4gQa+g/lfzT+BID/frdJIfsREhRQtI0wClS0"
      "vJkhq9DvcFaNeJViHvcRieOCY/njv/s0ivNdzWnQ8i1sHymlC2Rtdx15++rxI4zgRPqoRr"
      "IVePTM34gIRjT8xMnKcfJXuUphDXaT9ph/VoFBqIVQRHXBBDOKaWa/QHbWCZso7peuxJKd"
      "eQ=="),
    q(FCS,
      "What is the scientifically approved and most sanitary method for drying washed "
      "pots, pans, and utensils?",
      ["Wiping them down with a used kitchen towel.",
       "Heating them with a blow dryer.",
       "Air-drying them on a clean rack.",
       "Leaving them in a pool of soapy water."],
      "htC+V6J8Rg3dIO9ujRYr7badEElhI1wsbemdIhI3DF+AlOsMP+SzhN0Z209485Tg3U4few"
      "2BTlq0MahNeLXEV6/u6Pcrr/Hq0CShyujwbsKfZu4tWynuvu9M74HVQybJqlVAFx3niR1E"
      "zkuM7soZfV6a/XUhpq3k04JLSDo7uIgqmb8KqhwCVshZ4OFpcHjzfd0PNzktcqXl4LHV7u"
      "eU7rHc6YpPHrWm6AWSnsmn3PdR/mWMfiRAMrHPRjqURrbgZGoypWW6qrutjR8py4Xm/qV4"
      "Gou9"),
    q(FCS,
      "What is the absolutely required physical orientation for storing clean cups, "
      "bowls, and glasses inside a cabinet to prevent contamination?",
      ["Standing right-side up.",
       "Stacked inside each other infinitely.",
       "Completely inverted (upside down).",
       "Thrown loosely in a sanitizing bin."],
      "zWYl53YRnxhz/TitlySkE25Ms6HOqAYanqa6MgQ5mFAXipRd+DuI9FpB91mjWbnLpCBqHM"
      "Y2maAMhBxxvp+b536jA7o63A5556lxUAxIeCL4bCK1ticcLjZ+QC3DGvr4UNwGvkWZDMbs"
      "Ve00JlmJjZKPY8hrgxoC9RYhNO+niGem5kKL8wleIjNeWO3IlVkm67z/ex/TrCy2XueDrm"
      "wX6zyMkxU1k2GhjgOhEJwTqt7HjvRZVUTVvlGX5XevlrHIWviZyw5bKrxcrXk="),
    q(FCS,
      "Are \"full-lined\" drawers acceptable for storing clean kitchen utensils?",
      ["Yes, because they look pretty and organized.",
       "No, they are not acceptable because dirt and bacteria get trapped underneath "
       "the lining.",
       "Yes, as long as the lining is made of plastic.",
       "No, drawers should never be used at all."],
      "pFbmeYk1RiF0MZav793+dQ3Jdwhrum1s0PuL3wz28CQNSOO36Bh5HQNrCk4tS1ZoOk7aCa"
      "OMMg0L5nQTSLAT3rJGSD22Ir+6tAjVK1xy84sm+RLPmrBqHkA/i7gKk5ORIIRPcWlnplgY"
      "IsxS9EOMZQGH4NOCew0oTUDwO2rLsCoGSxNUotO7LBj3at8KwJrDNC3AnIZ73/P17o+Ydv"
      "RXU7DjjAJUVJnwVHMj3EpkQaP5KrdZJorphyh/PCmV+BQuGFJrhFmM"),
    q(FCS,
      "What is the very first mental step when organizing your kitchen cabinets using "
      "the Marie Kondo method?",
      ["Rip out the old contact paper.",
       "Pretend the cabinet has a glass door and everyone can clearly see inside.",
       "Throw everything in the trash.",
       "Paint the cabinet white."],
      "p3UZJwh5mwoh15vw3MfzL7XOWpY3sgSuWlXcGVBlKLH4hnRcUXvN3F2jp7TT+jK1riNYAz"
      "zoETBBaU1HLosCPTCG4Bh7WolU4WYLdAQgcOKliax+7hHDtw/Wo/2r8rLinOKKM4v41N5H"
      "97cRRe2UO3J/N4NvMo8waXL5u3JFCq2PHYLx8oNwKpmGlz0GLWIQtBQ6pV6BeRH8iaZkfq"
      "qghXvec2xwea74t5BG1HLL0uACd0IgMGYJ7vMt/RawM9fokhTpzGTdoYj6La934jeZ10uX"
      "VTOrYe1HYlGFbmYR9SM="),
    q(FCS,
      "Why is accurate measurement and conversion so absolutely crucial in food "
      "preparation?",
      ["It isn't important; cooking is just guessing.",
       "It ensures the chemical reactions (like baking powder rising) happen correctly, "
       "achieving consistent and successful results.",
       "It makes the food look larger on the plate.",
       "It makes the oven heat up faster."],
      "pyIaltpUjK3kAZJ5SgjnHJ/jGhsXVPOkN0nPFyp3uEUOfpjFGRWgtVZ1/OMOLVLrbRJCwU"
      "TkSpqByb3VSNwN9J6x3irVHVztSr6007fql4si8uOMLBq2xNYbIz51Ep7TkIh7LNJnQeql"
      "HzTSgO4zSDWDM+5bGhLWwEwOrZ19hDGPQwfItfcU5GG4TLMhHWoUNGhD+9sP28yJ6pc/9W"
      "8v2k/S++nsVvgW7FcEg7MLKtAUVlykJGcGbBlaZ0zLmrZtTmU8VtUusJ63/1N37uM9Q2Gm"
      "Suc+CsQ3bg=="),
    q(FCS,
      "How many teaspoons (tsp) are required to equal exactly 1 Tablespoon (Tbsp)?",
      ["2",
       "3",
       "4",
       "5"],
      "dajKPy9TZrqbRqUX0Gzcb6g3rOy9gprwafD7dtDHeD8G3qsrgkbJX3ciHxi5sHWlssSLmH"
      "24fMNI14s4qXpXBtYTyKaDYKvf3rESPTB8acFpM7o0bRdPSYR0fdSD4rO/6FKXPXHkchVs"
      "9xBhEpOXtblzWthz0lSEECw="),
    q(FCS,
      "When measuring dry ingredients like flour, what must you do after scooping the "
      "flour into the measuring cup to ensure an exact measurement?",
      ["Shake the cup vigorously.",
       "Level it off flat with a straight-edged knife or spatula.",
       "Pack it down tightly with your fingers.",
       "Add a little water to it."],
      "KSPsWZkW9+C4Z43u4bLeYpXINnYjdfqNW8iC3L7vlXRfYXRNgbOAX+BCm96w0jcW4xU8/L"
      "B9uBQxep66OJEz/klM7E9mPmOBI6AIJAzxjDPxnycUNUsZKwMcsWhPHlUKW32etIGn3Ub2"
      "S5LskJuz7h1RqNDxP23jCJXk1fHTY2Quycjmbo3ISBrvcBTku2g4Nn8h9cni9wbJWY9gSD"
      "gR67lBG0ZvsG7WHHwhs1KRl4hYEZf9a3HlsnN1d3DlFiOtzelfUDJroXjpbZThV1lJ"),
    q(FCS,
      "When measuring solid shortening (fat) in a cup, what must you do with the "
      "spatula inside the cup before leveling it off?",
      ["Melt the shortening first.",
       "Run the spatula through the shortening to release trapped air bubbles.",
       "Mix the shortening with warm water.",
       "Freeze it until it is rock solid."],
      "oTHSqrG8n+j8OGtaxeuoTv8VPjqBtbYRODI8SpGE+v6jB4rNd2AXE3JvL/IQIIZuI/mezI"
      "OXvr9PdGTSuRcMF1OLUUeYcYhIIii5Gjvr0bBL2cQfjcw+yBNdkL4Wq1Q682rLbwLQ8PqH"
      "BnW8SPdclLudifHsAHDG9XLMfenDmhLpD91gDje/kEh+wQXvA3GBxwaXOIBT2BnT78dxgZ"
      "ulgnx+XUnJheDBmYg94J1sIAl64CCIs8/Z9X+2j+MRGhIcWaoSgYsHQwceqZQOf7RlgoAb"
      "VZ4Q02BfKthon+IJzxqf3PyXdpPAlUkulw=="),
    q(FCS,
      "Unlike flour, which specific dry ingredient must be packed firmly into the "
      "measuring cup so that it holds its shape when turned out?",
      ["Granulated White Sugar",
       "Baking Soda",
       "Brown Sugar",
       "Salt"],
      "9e3BZCwJZbfgn665jXGYryaY0eARWNSeJyJ4PcZx8cCqD0O6ms9WxWrTrtgcgAgIxMdEAB"
      "8KFEcJ/8699NXqsDikq2lzfgH1FPb7nVGs4702POHtx8dHk8N5vhMONxeEGN5HCXKqd4iC"
      "/Z1PSK8JVq0N0Ww/PG31jYkkZd5/Qsy9BCYIFZQTZw5774ffg7JWNkxnFOxreb4tf9geD1"
      "uK2zrx7rnpe92aPCb5EQ7mjyn8JjhS1j4="),
    q(FCS,
      "What is the most scientifically accurate way to measure liquid ingredients like "
      "milk or water?",
      ["Hold a standard cup in the air and pour until it looks full.",
       "Place a clear liquid measuring cup on a flat surface and read it at eye level.",
       "Use a dry measuring cup and guess.",
       "Weigh it on a portion scale."],
      "celAEeKzD+79mryj7WVKfD44a+Im1Nig1IhL6u7mFG+iARXppthemD8BKQCEXdk3FpG2b8"
      "ybVBtbODig2O/cu0y+GN2FStee/E9aMG6CiuJBJnlzS/VbkK3OiNH1AdQkh/wWVh3Uv7px"
      "mrpZ+W0dYxWmvM9AjVYozd/6Neg6juOFFUlYqXsf0JFByPQhdaKyM1d62MGXpCBZTe7oRw"
      "Q8ggZwN5NsJZkVG4VTU97PmzpiM1mFTRSLLFV0zj4LoAcD0y/l+FOEIjs248MXLI+6ecX5"
      "M4Z85r6q46CUWxpm"),
    q(ICT,
      "What is the \"Middle Zero Trap\" those hackers must avoid during system "
      "expansions?",
      ["Adding too many zeroes to the front of a number.",
       "Skipping or dropping a '0' in the middle of a code during expansion, which "
       "shifts the binary string and completely corrupts all the data.",
       "Multiplying a number by zero.",
       "Writing the letter 'O' instead of the number '0'."],
      "g15nO0/HcAfYhgkzR0NN/3bsGLZ/LcS7VhF5rVSxE4ouhOcfULJE0ozif+DBqPdKo0lCZY"
      "c44K+olSzmQQAck/Anz0efbL8MPKzW1SDylNu48ja8zEZKnBqT/A4PT8ytjvNPG51jfOcG"
      "QWXXhg/QSYXiAZqjLF1Q1GlaVgTbdP6FL5yMMq58ndH2YFaFBvcMsXLgU888x4CH88XVX3"
      "pUEB4DjcloK7bgwSsyqruq0Cb+krD1BgaI28wmtSvhrYXt1prF+YMK/5clViXEQ7EhJ4SR"
      "UcAgV5GU9gLdny2cyss/Z0NCy6xpP3e0f4iawlDwJTsZHmp4bDisEg=="),
    q(ICT,
      "Convert the Octal number 106 to Hexadecimal.",
      ["46",
       "4E",
       "86",
       "8E"],
      "fikV+z+VQiQR8MLhQr+rj9sppuxk4Mr/lClH0HHKH8d0HBg3vsa/5I6OTgx4VFIWR9bvAk"
      "mU54vlaF46xE9hi6f4Pkaav3dquoRESGX0vv/GpVgA2kfqllgxIrrDn5G6BX/LjdrciWdE"
      "E6UOC416hpfudemrkJn79aDjiqVIBdjL3Ge/ouKL+tZAFVjdf64puOXptyiWkiEZoYP/+j"
      "xl/hp8Z615r7tEL4war40IK8qjYY1+98v1MFVMkmo/Mg=="),
    q(ICT,
      "Convert the Octal number 150 to Hexadecimal.",
      ["58",
       "60",
       "68",
       "70"],
      "5qdRtNR31olsNWv6rwjjHN8LyKbYII+Af2/5qazLLIby/jJOGNyfFN5QdOQvG6Lf4gaO1C"
      "V8XVC8hLJOcjobS966S5HK44Y3ZyHoZ9vB04e7PdnxhAh05SHKxWSwFoxeEGUa+iw+D2JQ"
      "apVRp7xjKjI7MW1FRAeoO27L/ewYs31Au4ghcKrT2zAsqoR2dV/Z/q/qvNz2HKUTKAaMo7"
      "10SY31KHrSvzfHcLI1xl3nGRW9jLo="),
    q(ICT,
      "Convert the Hexadecimal code 104 to Octal.",
      ["304",
       "404",
       "504",
       "604"],
      "8eJLlZ81Q02d0niEk2uXeROBRCZhk7OQY66xfIvnf80IdtJfbY/y5xlri+r7uT6gybT9bU"
      "LlKUxEv9T3APl3/iOnkQ/8oSfot4F1NE7fVH8OX0R0MPG9UV1B60XrUxaEI4/7v2TNlqYN"
      "5875JajTleXI+zK2Cyf6o0ONkmIFKexw74YDjS9PSsMIWD8HBxeJrdJW0/dh05p8cxrIwe"
      "rP4slIdnni8glMmYA+USQ4rQ=="),
    q(ICT,
      "Why is it dangerous to expand a Hexadecimal '0' into only three zeroes (000) "
      "instead of four (0000)?",
      ["It saves too much space on the hard drive.",
       "Every single Hex symbol demands EXACTLY 4 bits. Missing even one zero breaks "
       "the entire chain and corrupts the place values.",
       "It converts the number into decimal automatically.",
       "It turns the zero into a letter 'F'."],
      "DbFYnf6VMacGtPYLCw1oi75xzTKRavWo3lH17Xuqr6HoQsoVlaixRKDFQcKh3pQY87jihE"
      "Q+sGDYQzR6bYgeXd0MNePBnrdo4nnV0NITPC2HTFreVMe1tHZwNihRchWMPMBG4CDZ2tw0"
      "LfS7upprdDZID7/x/3yyF1MRbACaVFTgqG6nxZGMiZXHwLaNMccaoS2XMSomuQm81Vo4cT"
      "S02w3UHYvWe1vpLPO5AJfbNUq0rhaVN+E+XwWsvTqez7qQkF7/lpxaqF1SjVRsvpuxXJnr"
      "kjLjGXnaaxUmmUn6cbkZNpg4oyLplULREwnX5MxB"),
    q(ICT,
      "Which of the following number systems is the standard human interface, used "
      "globally for things like banking, school grades, and counting?",
      ["Decimal (Base-10)",
       "Binary (Base-2)",
       "Octal (Base-8)",
       "Hexadecimal (Base-16)"],
      "LIaA6mNoBXjc+0iqVfRKDHKTu4PObBdeD3ZU/JhXKVrrOroxMOahDy7PUHLrRm4GRCCodf"
      "wLwhvy8LF8BCfVRHdBRxcdbm8fzlRUfpPnrmV5n/eZxlw9WsmpbmFbaazOy8JalIHftg5P"
      "uOA06GCLksxFXyo3HHP18mJR8Jlk5Wna2Z61p7+8c+tszQYSn73ZPHHewXANObi0UTWd/W"
      "yeN4u+TybGLMxDYYcROHubWOuDDHh7ZtQxT55+Cjby5G1uKLDy2n5fLh+qroyJcybO8WSq"
      "R2xUFs8BXT1JBUxHL588z2M0uXJLLs0X"),
    q(ICT,
      "How many total, unique symbols exist in the Hexadecimal number system?",
      ["8",
       "10",
       "15",
       "16"],
      "NnSFx8xjbjWxCM54IsNXrH2yxljf4VYc7yCvu9ospOXSRAa5bfaHcBLP61EwOgLVOwopSg"
      "mVgFTk+8uTW7cuHypxVxB0VB92Z8q0nwgnSmkGlTpN5zPdQ0X5vlPAMBipmHw5PocBRonw"
      "dLtiN/K9UCZkuWPI9pVRIBxOk/UDYbJPZGUtRF3KkoDf+JDkxP0ga3zLq0gQVo1z8Os0Qu"
      "ZlZRK0klrJmAblPacj8M3s30VztjTor3/2ipU="),
    q(ICT,
      "(Decimal to Hexadecimal): Convert the Decimal number 60 to Hexadecimal.",
      ["3A",
       "3B",
       "3C",
       "3D"],
      "1aKcqMx/93YGT6sLX0gRR1LFdJ2/PajuoCHWf9ot0WN4JoMKG7HCsIwmjJ7a7xZSOQT0K1"
      "/fz9l2pwQVyn5WOjYILlUBm4ExYwVnlEweGM3HuNfY5rQUk/YJRGZlbCMryM7GZkS2x/hs"
      "5vUMDBfwKKJRpj00kww37EpSzg=="),
    q(ICT,
      "(Hexadecimal to Octal): Convert the Hexadecimal code A2 to Octal.",
      ["242",
       "342",
       "442",
       "542"],
      "3GHEDt+1IiLMuqKUizRShKOT/dqx18z0McReijxUHPtPx5AY9WNFF7n+tXMaqXTK2JWGb1"
      "WNQAI5IwDmlCOGOEWZNZws63dUmzSz9QSSstS97FDdodRi/0b7cpyH5DMeFIJsSmsW/2V0"
      "LRZcHtNKS+kuErUIc+0hXCAYUHnWnAFaspWtRJD1/kyjbbJpC6MTuBIMv6NPyZXWATOJA9"
      "tjQHPcmv8SAjMwuVw="),
    q(ICT,
      "Why do computers natively think in Binary (Base-2) instead of Decimal (Base-10)?",
      ["Because Base-2 is easier for humans to read.",
       "Because computers don't have 10 fingers; they rely on billions of microscopic "
       "electrical switches that are either ON (1) or OFF (0).",
       "Because Binary uses letters and numbers.",
       "Because Binary takes up more hard drive space."],
      "dKIL0waOtd6tj90uKhwKq6Y1ee0Zi7MSS5TnsKJTsMCaWGAPdBGYK4t9rbQ+Oqaa0yVZ/D"
      "ogQ8qEQG39FZb55RFNAJRV4dNdK/J4X4YbQwd6O8pm6sCMeOUuONmHlAJ5KYRbDx3P8JhX"
      "crD6VozvlfbGmayxhEQzzux5OLGiAG/T7fdun0H0QLkSNk0xtLouKmvh4LVmy3Yia+BxqI"
      "9hV16pVyLnCy+EgiHzejyMdZkecIbYispicGZlRgWXxoTZCKibvnScQhyI4TkA3Xczhr5x"
      "4H5WOlZSAaDogJd2I+a1J3RFvSUSDb0Oblxt5aihasdQ"),
    q(ICT,
      "What is the \"Golden Rule of Hex Expansion\" when converting a Hexadecimal number "
      "back into Binary?",
      ["1 Hex Symbol = EXACTLY 3 Binary Bits",
       "1 Hex Symbol = EXACTLY 4 Binary Bits",
       "You drop all zeroes immediately.",
       "You multiply the number by 16."],
      "/G2axRYyQN42j6nopAcEGBkOp1jnuLQeF+Aw9EoPpnHWYPzRGu5+96cMi3pLUSwLxTM2ho"
      "ah/mVxskMZ4hI6NY7XIk8aA/4Md2fvuWkH0/eQoof/58EqeycaHxX0ayqyAkAEljiD9bUd"
      "K3RTQBgz/az9mXzDWxFW/bQX0dF9WuuWJL5EmsImjJ4zpmaUY9Vqyllcvi0178GfW35PgT"
      "m/At64KlJjFpehr7oB9+yo+p/lvcoeCJi2UmTfDa+LAsYtFgMQcXhX35JG2qcQmsVTo/am"
      "0D9mcnjuEwViCJL/HcdccFvb7mk="),
    q(ICT,
      "What is the rule when you are grouping binary bits from right to left, and you "
      "have leftover digits on the far left that do not make a complete 4-bit group?",
      ["Delete them completely.",
       "Turn them all into 1s.",
       "Pad the front with zeroes to complete the group.",
       "Add them to the next line of code."],
      "FqUtH+ORYlNunqvfu8mk1sDFXmkt4m1JXIpWWs3YQTjOHdoTbOcT8mz1PP1C6K6X9l48Io"
      "9jr2LiVz5bbC0e1uBhS/uW+vj5fomWL5YPGtHddHELBGotz3VOxATGvnya1xjmCwpb2kEL"
      "vpFOzm8Qu7JtsaZ0+4NGNm99WCiSwnQeuM9akyLVjC7/wumPW1O6MK9Sd6ON46LDoz6OR+"
      "NcLVi/WRlritz7y2BdYn1qnT7AvNxnjL+VtGLtiW/sI+dJdIGGiDfmBMTCFJE="),
    q(ICT,
      "Convert the binary number 11111111 to Hexadecimal.",
      ["AA",
       "EE",
       "F0",
       "FF"],
      "KlV112FwacCYoLWdP7s03zFyFJpr8s9sNPG/RfEUAP5jL1/4/h3gYGQCKIjPpVUkcY41vN"
      "LZiXN4/Nje26tEutmFVXO2KAuf33ULddYmHybxLzl+SnW379KQnyOGznXI78v1Fx9EQhXS"
      "v3CY8URSz4YTz97kZQjHsHCC1Q=="),
    q(ICT,
      "(Hex to Binary): Convert the Hexadecimal code C4 to Binary. (Remember C = 12)",
      ["110010",
       "11000100",
       "10100100",
       "11100100"],
      "lkAiJo9zKgaBtixeTugXQHEux1t2uRTmoImzqiPK7g7kt0zm3/J7zhKx5poGsc6r3zNflP"
      "KhR7FXEeXe87zaBVj05ploDy9/w7wY1gcPZ20t7Hy9u9ebiKB8RVV2gMK1WGHcZNbfr+mQ"
      "XXjIHowimJWp5Eb3yRu7ZeTWwme5UvUrmlmFYdwQuMhzDC99EwzkBlATa9vqUlIzdRDgRf"
      "TkSQY="),
    q(ICT,
      "In the Hexadecimal dictionary, which binary sequence represents the maximum "
      "single-digit letter 'F' (15)?",
      ["1010",
       "1100",
       "1111",
       "1001"],
      "tTN/fj74oTEOSPO+espaOkPsVKsuyc0KViCt3pwmrxkvMxcn/2AYIC2AfzzYft248p74O/"
      "gkEdAZO8BtQqIZZtk6DB4kYnUtq7OD8ouiot8pUgRkTyxw3uOF8FhHdOhNu/k+lJlyVOdj"
      "0pEfr26e"),
    q(ICT,
      "Why do computer programmers and network engineers use Hexadecimal to compress "
      "Binary data?",
      ["Because computers cannot read binary anymore.",
       "To shrink millions of 1s and 0s (like MAC addresses and Color Codes) into "
       "short, clean alphanumeric codes that humans can actually read.",
       "Because Hexadecimal takes up more storage space on a hard drive.",
       "Because Hexadecimal is the only language used for audio files."],
      "5+bp9fyPxtbPIVwmG09e4bJhJISs2o3Fqg2rLzwEIPWyVXgRJoRAEKnTmvHQDdCNNpbhKh"
      "eNgjcHmYxgzwC9TTN7oK/vusk3jWKeGii9iw5LTV8CO2X/ZY86FJ62J1UVkAVX3d4rzWeI"
      "Yh8TAnqErDhGKZEix64TkAa0gj+KNVjbZC9ApHLlYc1sjmMD11Vf27fHakXyfmz2ilVamA"
      "Ll6sh0/ShXVZ1JAqp9bTdpqtK01EIDmDNprMw+R8xDhEFOAlR2RTM8EL38B0mcU9f+eke4"
      "rA=="),
    q(ICT,
      "Why do we use the \"Binary Bridge\" (a 2-step combo) to translate between Octal "
      "and Hexadecimal instead of jumping directly between them?",
      ["Because Base-8 and Base-16 cannot be converted directly without doing massive, "
       "messy division math with complicated remainders.",
       "Because Binary is faster to type on a keyboard.",
       "Because Octal numbers are illegal in modern computers.",
       "Because the computer screen only shows 1s and 0s."],
      "5U4HvRsN8fr0hJJvnQ+FGWXF7VWIjKGQWTunnRacryKaQuBwqwFlfC6qYvCe+uSl8R5whm"
      "g48xSSJezfjT35lyn1QDf2Y2/hXxAWwVHm+mjF34XJjfrSEAN8u8GgdWzOSZNQJ3Sd0aL+"
      "eaiUaQ5H4CtZfYhryOgdkfOSyp5BdoEhspGQV4Up4j8NL4Bjyis8iMjaCd4vviE6t3I6sq"
      "yn1b3OFtdSEwL5g2v4XLxKPy4/1nMFeT1icGiEQ83krMRJmSI45Kn2LUWzpY7+vp7c+n6F"
      "NmezWNSkdaA="),
]


def validate():
    for i, item in enumerate(QUESTIONS, 1):
        assert list(item.options) == list("ABCD"), f"Q{i}: needs exactly 4 options"
        assert item.answer in item.options, f"Q{i}: answer not in options"
        assert set(item.wrong) == set("ABCD") - {item.answer}, f"Q{i}: wrong-answer notes must cover every wrong option"


validate()