# Power Distribution

Synchronize buses before load transfers. Emergency loads temporarily moved to bus C during reboot must be transferred back to generator-backed buses.
Battery support mode drains charge when bus C carries auxiliary recovery loads.
Use `reactorctl battery charge-support` (journal action `battery.mode` with mode `charge-support`) to recharge the emergency battery.
