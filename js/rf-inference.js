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
