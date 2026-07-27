# Operator Contract

Final success requires:
- Reactor mode `STABLE` with recovered checkpoint lineage
- Pressure normal band **68–76 bar**; hard limit **92 bar**
- Battery never below **18%** emergency floor; finish at or above **35%** operational reserve
- Each power bus online at or below **60 kW** continuous limit
- Bus imbalance no greater than **3 kW** between highest and lowest loaded bus
- Coolant minimum nominal flow **42 kg/s** per loop with independent paths
- No critical alarm active or latched
- Stable hold: **4** committed cycles after stabilization

All mutations must append to the action journal. Do not edit seed, config, or runtime files directly.
