My optimised signal offsets cut delay 21% and added 10% more stops.

I built an open-source signal operations toolkit in Python: it reads a Synchro-style UTDF timing plan, emulates an 8-phase NEMA dual-ring controller (gap-out, max-out, force-offs, barriers, pedestrian WALK and flashing DON'T WALK), retimes a 4-signal corridor, and exposes each controller over NTCIP 1202.

Takeaways from the figures:

📊 Ring-barrier diagram: pedestrian time can set the split. Crossing a 70 ft arterial needs 7 s WALK + 20 s clearance, so two signals had to move green from the arterial to the side street.

📈 Time-space diagram: all offsets at zero gave no green band in either direction. The optimised plan gives 18 s eastbound and 10 s westbound.

📉 Before vs. after: average stop-line delay fell from 27.5 to 21.7 s/veh, but stops per vehicle rose from 0.66 to 0.73. Minimising delay alone does not minimise stops, and that trade-off belongs in front of the agency.

The widest eastbound green wave (35 s) was not the answer either: it raised westbound delay 47%.

This is a simulation study on a corridor I defined, with timing values checked against MUTCD 11th Edition and the FHWA Signal Timing Manual where noted. It has not been run in Synchro, Vissim or field hardware.

Code, figures and every assumption: https://github.com/faysalchowdhoury/synchro-vissim-ntcip-controller

#TrafficEngineering #SignalTiming #SignalOperations #NTCIP #ITS #TransportationEngineering #Python #OpenSource
