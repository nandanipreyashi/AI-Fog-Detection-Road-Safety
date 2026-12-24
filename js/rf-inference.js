/**
 * Client-side Random Forest Inference Engine
 *
 * Loads the scikit-learn trained Random Forest exported to model/rf_model.json
 * and runs deterministic decision-tree ensemble traversal directly in the browser.
 */

export const SAFETY_GUIDANCE = {
  clear: {
    label: "Clear Road",
    badge: "CLEAR",
    alertLevel: "NOMINAL VISIBILITY",
    severityClass: "severity-clear",
    visibilityEstimate: "> 500 m (Clear Optical Path)",
    speedAdvice: "Standard Posted Limit",
    headlightAdvice: "Daytime Running / Standard Low Beam",
    summary: "Clear road conditions detected. Road markings, edges, and distant objects appear well-defined.",
    recommendations: [
      "Continue following standard highway speed limits and safe traffic gaps.",
      "Keep windshield wipers and glass clean to maintain optical clarity.",
      "Monitor upcoming weather changes when entering valleys or bridges.",
    ],
  },
  moderate_fog: {
    label: "Moderate Fog",
    badge: "MODERATE FOG",
    alertLevel: "REDUCED VISIBILITY CAUTION",
    severityClass: "severity-moderate",
    visibilityEstimate: "150 m – 400 m (Partial Scattering)",
    speedAdvice: "Reduce Speed by 25–35%",
    headlightAdvice: "Low-Beam Headlights + Front Fog Lamps",
    summary: "Moderate fog conditions detected. Distant contrast is attenuated and lane boundaries appear softened.",
    recommendations: [
      "Reduce cruising speed and expand following distance to at least 4–5 seconds.",
      "Use low-beam headlights or fog lamps; avoid high beams which reflect off mist.",
      "Avoid sudden lane changes or risky overtaking maneuvers.",
    ],
  },
  heavy_fog: {
    label: "Heavy Fog",
    badge: "HEAVY FOG",
    alertLevel: "CRITICAL LOW VISIBILITY",
    severityClass: "severity-heavy",
    visibilityEstimate: "< 150 m (Dense Atmospheric Veil)",
    speedAdvice: "Crawl Speed / Safe Pull-Over Ready",
    headlightAdvice: "Low Beams + Front & Rear Fog Lamps",
    summary: "Heavy fog conditions detected. Scene contrast and structural edge density are severely degraded.",
    recommendations: [
      "Slow down immediately and maintain a wide safety buffer behind ahead vehicles.",
      "Use low-beam headlights plus front and rear fog lights; track the right-edge lane line.",
      "Do not overtake; if visibility drops near zero, exit roadway safely and engage hazards.",
      "Cross-check official meteorological warnings and local highway advisories.",
    ],
  },
};

export class RandomForestBrowserModel {
  constructor(modelData) {
    this.modelData = modelData;
    this.classes = modelData.classes;
    this.features = modelData.features;
    this.trees = modelData.trees;
    this.preprocessing = modelData.preprocessing;
  }

  static async load(url = "./model/rf_model.json") {
    const response = await fetch(url, { cache: "no-cache" });
    if (!response.ok) {
      throw new Error(`Failed to load model artifact (${response.status}): ${url}`);
    }
    const json = await response.json();
    return new RandomForestBrowserModel(json);
  }

  /**
   * Traverse every tree in the Random Forest ensemble and average leaf distributions.
   * Matches scikit-learn RandomForestClassifier.predict_proba() output.
   */
  predict(featureDict) {
    const vector = this.features.map((name) => {
      const val = featureDict[name];
      if (typeof val !== "number" || Number.isNaN(val)) {
        throw new Error(`Missing or invalid feature value for '${name}'`);
      }
      return val;
    });

    const numClasses = this.classes.length;
    const avgProbs = new Float64Array(numClasses);

    for (let t = 0; t < this.trees.length; t++) {
      const tree = this.trees[t];
      let node = 0;
      while (tree.children_left[node] !== -1) {
        const featIdx = tree.feature[node];
        const threshold = tree.threshold[node];
        node = vector[featIdx] <= threshold
          ? tree.children_left[node]
          : tree.children_right[node];
      }
      const leafProbs = tree.value[node];
      for (let c = 0; c < numClasses; c++) {
        avgProbs[c] += leafProbs[c];
      }
    }

    const nTrees = this.trees.length;
    const probabilities = {};
    let bestIdx = 0;
    for (let c = 0; c < numClasses; c++) {
      const prob = avgProbs[c] / nTrees;
      probabilities[this.classes[c]] = Number(prob.toFixed(4));
      if (prob > avgProbs[bestIdx] / nTrees) {
        bestIdx = c;
      }
    }

    const predictedClass = this.classes[bestIdx];
    const confidence = probabilities[predictedClass];

    return {
      predictedClass,
      confidence,
      probabilities,
      guidance: SAFETY_GUIDANCE[predictedClass],
      treeCount: nTrees,
    };
  }
}
