# The DiDi tip and the card for going by car (Beta 1.1.1)

**Why.** Some stations lie close together, but the train between them goes a long way round. The app then planned a trip of two hours for a place 20 minutes away by car, and said nothing.
Street taxis have become rare in China: people book a car with DiDi and type in where they are going, so a card to show the driver is the exception.

**What the owner chose** (samples: "Taxi tip …", "DiDi tip sample"): one line under the trip (A), a popup that says why, and a dashed line on the map, which moves closer (C).

**When it comes up.** The quickest way by train takes at least 45 minutes more than the car and at least twice as long (real times, with the wait); up to 45 km; same side of the border; not over open water
(the mouth of the Pearl River, the strait to Hainan), not to Lo Wu (closed area), not under 1 km. The time by car is an estimate, so the text says "about".

**The card for going by car** is one piece of code (`carHTML`): copy the name for DiDi, open it in Amap, and small below: "Taking a street taxi? Show the driver". It is used in the popup, on every step of a trip that needs
a car, on arrival and in the guide. In Hong Kong and Macau it says taxi and has no DiDi button. Help has the question a DiDi driver may ask: 手机尾号？ (the last digits of your phone number).

**Not done on purpose:** no prices (they change with time and place), no second car service (Amap and Meituan pass their bookings on to several, DiDi is the one visitors can use in English).

**Tests:** `source/tools/taxi.js`.
