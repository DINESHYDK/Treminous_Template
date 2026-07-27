from reactorctl.output import forecast as _forecast

__all__ = ["forecast"]


def forecast(state, cycles):
    return _forecast(state, cycles)
