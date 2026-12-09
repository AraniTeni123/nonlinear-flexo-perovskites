# registration/

The record that every prediction and threshold was fixed before the data it judges existed.

- `readings/`: the readings exactly as printed on the cluster, each with the time it was recorded (protocol readings by
  date, wall readings, the frozen strained-wall prediction, early outputs). `raw/` holds three longer outputs.
- The registration files themselves are in `code/prot/` once collected: `protocol_readings.json` (bulk readings and
  expectations), `wall_procedure.json` (the common wall procedure), `fs_wall_readings.json` (the strained walls),
  `modulus_readings.json` (the modulus check and R1m); each material's frozen wall prediction is its
  `<cell>/wall/wall_pred.json` in `results/`. Each records the clock time (IST) at which it was written.
