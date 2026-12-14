# Reproduce a diagram

From the package root:

```sh
python3 skills/wuxi-fig/scripts/draw_example.py interaction check-in.svg
python3 skills/wuxi-fig/scripts/draw_example.py state retry.svg --style tech --frames-dir frames
```

[Edit the scenario](../skills/wuxi-fig/scripts/scenario_layouts.py) in a local copy, or import the helpers in [svgkit.py](../skills/wuxi-fig/scripts/svgkit.py) from your own script. Re-run the command after changing labels. See [other layouts](../skills/wuxi-fig/references/views.png).
