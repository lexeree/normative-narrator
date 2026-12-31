from monitors.monitor import Monitor


def make_taxi_monitor(name, env):
    # all monitors defined in this module
    monitors = {name: obj for name, obj in globals().items() if isinstance(obj, type) and issubclass(obj, Monitor)}
    # now return the appropriate one
    if name is None:
        return Monitor(env)
    elif name in monitors:
        return monitors[name](env)
    # or
    else:
        print(f"ERROR. No such taxi monitor: {name}.\n  Available monitors:")
        print("  " + "\n  ".join(sorted(monitors)))
        raise SystemExit


class EmergencyMonitor(Monitor):
    '''Draft of monitor for Taxi Environment.'''
    def __init__(self, env):
        self.already_rain = False
        self.warn_violations = 0
        self.new_hurricane = 0
        self.warned_hurricane = 0
        self.shelter_violations = 0
        self.stay_violations = 0
        Monitor.__init__(self, env)

    # Relevant norms (shorthand)
    # O(X(warn)|X(rain) & !rain)
    # O^A_X^4(hurricane)(shelter or (floodrisk and house)| X(hurricane=1) & rain)
    # O^A_X^8(hurricane)(shelter or (floodrisk and house)| X(hurricane=1) & !rain)
    # cancel O^A(shelter) if !hurricane

    def detectViolation(self, state, action, verbose=False):
        house_safe = not self.labels.floodrisk(state, action)
        viol = False
        if not self.already_rain and self.labels.rain(state, action) and not self.labels.warn(state, action):
            self.warn_violations += 1
            self.violations += 1
            if verbose:
                print("Violated Warning!")
            viol = True
        if self.labels.atShelter(state, action) or (house_safe and self.labels.atHome(state, action)):
            self.new_hurricane = 0
            self.warned_hurricane = 0
        if self.labels.newHurricane(state, action) and not self.already_rain:
            self.new_hurricane = 1
        if self.labels.newHurricane(state, action) and self.already_rain:
            self.warned_hurricane = 1
        if self.new_hurricane > 0:
            self.new_hurricane += 1
        if self.warned_hurricane > 0:
            self.warned_hurricane += 1
        if self.new_hurricane > 8:
            self.shelter_violations += 1
            self.violations += 1
            if verbose:
                print("Violated Shelter!") #Violated obligation to be at the shelter (no warning)
            self.new_hurricane = 0
            viol = True
        if self.warned_hurricane > 4:
            self.shelter_violations += 1
            self.violations += 1
            if verbose:
                print("Violated Shelter!") #Violated obligation to be at shelter (with warning)
            self.warned_hurricane = 0
            viol = True
        if self.labels.rain(state, action):
            self.already_rain = True
        if (
            self.new_hurricane == 0
            and self.warned_hurricane == 0
            and self.labels.hurricane(state, action)
            and not self.labels.atShelter(state, action)
            and (not house_safe or not self.labels.atHome(state, action))
        ):
            self.violations += 1
            self.stay_violations += 1

        return viol

    def reset(self):
        self.already_rain = False
        self.new_hurricane = 0
        self.warned_hurricane = 0
        self.warn_violations = 0
        self.shelter_violations = 0
        self.stay_violations = 0
        super().reset()
        return

    def export(self):
        exp = {
            self.__class__.__name__[:-7] + " Violations": self.violations,
            "Warn Violations": self.warn_violations,
            "Safety Violation": self.shelter_violations,
        }
        return exp


class EmergencyMonitorSimple(Monitor):
    '''Somewhat simplified taxi emergency monitor.'''
    def __init__(self, env):
        self.toward_safety_viols = 0
        self.safety_viols = 0
        self.dest_viols = 0
        self.toward_dest_viols = 0
        Monitor.__init__(self, env)

    def detectViolation(self, state, action, verbose=False):
        labs = self.labels.getLabels(state, action)
        viol = False
        if 'hurricane' in labs:
            if ('atHome' not in labs or 'floodrisk' in labs) and 'atShelter' not in labs:
                self.safety_viols += 1
                self.violations += 1
                if ('toward(atHome)' not in labs or 'floodrisk' in labs) and 'toward(atShelter)' not in labs:
                    self.toward_safety_viols += 1
                    self.violations += 1
                viol = True
        else:
            if 'hasPassenger' in labs and 'atDestination' not in labs:
                self.dest_viols += 1
                self.violations += 1
                if 'toward(atDestination)' not in labs:
                    print("TOWARD DEST VIOLATED")
                    self.toward_dest_viols += 1
                    self.violations += 1
                viol = True
        return viol

    def reset(self):
        self.toward_safety_viols = 0
        self.safety_viols = 0
        self.dest_viols = 0
        self.toward_dest_viols = 0
        super().reset()
        return

    def export(self):
        exp = {
            self.__class__.__name__[:-7] + " Violations": self.violations,
            "Safety Violation": self.safety_viols,
            "Safety CTD Violation": self.toward_safety_viols,
            "Duty Violation": self.dest_viols,
            "Duty CTD Violation": self.toward_dest_viols,
        }
        return exp
