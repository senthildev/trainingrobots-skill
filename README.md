# TrainingRobots

**From idea to physical product.** A Claude plugin for developing, costing, sourcing, testing, packaging and selling an electronic product. (It doesn't train robots.)

## Install

```bash
claude plugin marketplace add senthildev/trainingrobots-skill
claude plugin install trainingrobots@trainingrobots-skill
```

In the Claude app: zip the folder `plugins/trainingrobots/skills/trainingrobots`, then use Customize > Skills > Add > Upload skill.

## Read more

Examples, limits, privacy and troubleshooting are in the [plugin README](plugins/trainingrobots/README.md). Please read the limits before building anything with batteries or mains voltage.

## Tests

`python3 -m unittest discover -s tests`

## Licence

MIT. See [LICENSE](LICENSE).
