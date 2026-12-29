# Fixed-clock decision protocol

Use planar coordinates in metres and displacements per source interval. The
decision clock runs at 23.976 ticks/s. After the last pedestrian update, query at
ticks 3, 6, 9, 12, 15 and 18. They correspond to source ages 1, 2, 3, 5, 6 and 7.
For age a, evaluate vehicle steps j from 1 to 10-a. The corresponding pedestrian
horizon is a+j. Neither a future position nor the entry label enters score_query.

## Inputs

Provide two (N,16,2) histories. End the pedestrian history at the last received
position and the vehicle history at the current query. For each of the 10-a valid
horizons provide the network separation D, joint projected scale S and projected
pedestrian component ep. S is the hypotenuse of the two projected scale components.
All distances and scales are in metres. Forecast training and the incumbent
warning system are external to this decision reference.

The five-step car speed at the last pedestrian update must reach 0.5 m/s.
The current vehicle must be within 4.5 m of the last pedestrian position or a
five-step constant-velocity forecast must reach at most 4.5 m. The first test
uses a strict range inequality. The latter includes equality.

## Three rules

The time-weighted comparator B averages distances from two vehicle extrapolations.
One uses 60% of the three-step and 40% of the five-step velocity. The other uses
average velocity since the last received pedestrian update. Both use the mean of
three-, five- and ten-step pedestrian velocities.

- Uniform uses D and margin 2S.
- Dynamic uses D and the fitted multiplier m, including reserve 0.10.
- Fusion11 uses 0.85D + 0.15CV and adds 0.15g to m. CV extrapolates both
  tracks with their five-step velocities. The two factors in g are multiplied.
  The first is the norm of the two- versus three-step vehicle velocity difference
  divided by three times the noise estimate, clipped to [0,1]. The second is
  the three- versus five-step difference norm divided by S+0.03, clipped to [0,2].
  The noise estimate is the median norm of the first 12 second differences of
  the 16 vehicle positions plus 0.006.

For the last two rules the margin is the maximum of S, the adjusted multiplier
times S, and the applicable floors. The speed is 9.99 times the norm of the
mean pedestrian displacement vector described above. E is the sum of the norms
of the three- versus ten-step velocity differences weighted by a+j for the
pedestrian and j for the vehicle. E measures disagreement between extrapolations.
Below 0.10 m/s the floor is 0.20E. Otherwise use 0.15E. Starting at 2 m/s also
enforce 2.5S+0.02 m. The fitted coefficients are listed in frozen_parameters.json.

## Decision and offline evaluation

For the selected prediction P, minimize P + 0.10 max(B-P,0) + margin over
valid horizons. Request only if the result is strictly below 2.98 m.
Use the earlier of that request and the incumbent request in each window.
Use 99 for silence. The optional entry_steps argument restricts offline scoring
to queries strictly before the first entry. Steps 1 to 10 indicate entry and
11 means no entry. Use the same restriction on incumbent ticks passed to summarize.

Count hits on all entering windows. Count advances only for moving vehicles
with an incumbent detection. A recovery is a new pre-entry detection on a
previous miss. Half counts at least 12 ticks of lead. For controls, a new alert
on a silent window and an earlier existing false alert are separate changes.
Compare every control tick, including silence. Preservation must be checked on
each evaluation inventory.
