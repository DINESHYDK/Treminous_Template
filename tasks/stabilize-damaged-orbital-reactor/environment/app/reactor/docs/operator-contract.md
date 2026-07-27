# Operator Contract

Final success requires:
- Reactor mode `STABLE` with recovered checkpoint lineage (initial modes include `EMERGENCY` and `RECOVERING`)
- Pressure normal band **68–76 bar** (`vessel_bar`); hard limit **92 bar**
- Battery never below **18%** emergency floor (`battery_pct`); finish at or above **35%** operational reserve
- Each power bus online (`online: true`, `synced`) at or below **60 kW** continuous limit (`load_kw`)
- Bus imbalance no greater than **3 kW** between highest and lowest loaded bus
- Coolant minimum nominal flow **42 kg/s** per loop (`flow_kgps` for `loop_a` and `loop_b`) with independent paths (`equalizer_active: false`)
- Pump modes include `off`, `low`, `nominal`, and loop-B `prime` (`pump_mode`)
- Access sectors listed under `unlocked`; valid unlock stores `token_digest`
- Journal actions include `checkpoint.recover`, `access.unlock`, `pump.set`, and `battery.mode`
- No critical alarm active or latched (`active: false`, `latched: false`, `severity`, `code`)
- Stable hold: **4** committed cycles after stabilization (`stable_hold_cycles`)
- Valve commands use `id` and `value`; pressure toggles use `enabled`
- Checkpoint recovery sets `checkpoint_recovered: true`
- Pressure controls: `recirculation`, `condenser_return`, `nitrogen_reserve_pct`, `relief_used`
- Thermal fields: `t_out`, `t_shield`, `t_shield_history`
- Power fields: `battery_mode`, `transfer_grace`, bus `loads`, `to_bus` transfers
- Journal entries carry `seq`, `action`, `args`, `cycle_cost`, `before_digest`, `after_digest`, `entry_hash`, and a **sha256** hash chain (64 hex chars)
- Seed prefix boot records include `boot.init`, `boot.partial-restore`, and `boot.lineage-seal`
- Allowed runtime writes include `runtime/telemetry.jsonl` and `logs/console.log`
- Read-only lookahead uses `reactorctl forecast --cycles`
- Verifier pytest harness may use `--ctrf` reporting

Static or hand-written runtime JSON edits are insufficient; recovery must be replayable from the preserved journal prefix plus legal CLI actions.
Harbor verifier assets include `independent_replay`, `analytical_checks`, `protected_manifest.json`, and `fixtures/mutation-cases.json` with `public-contract-normalized.json`.

All mutations must append to the action journal. Do not edit seed, config, or runtime files directly.
