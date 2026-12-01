import { useEffect, useState } from "react";
import { NavLink, Routes, Route, Navigate } from "react-router-dom";
import {
  Sprout,
  LayoutDashboard,
  TrendingUp,
  MapPinned,
  Leaf,
  ArrowUpRight,
  MapPin,
  Fuel,
} from "lucide-react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import api from "./api";

function useAutomaticWeather(region, predictionDate, setForm) {
  const [weatherStatus, setWeatherStatus] = useState(
    'Weather will load automatically.'
  );

  useEffect(() => {
    if (!region || !predictionDate) return;

    let active = true;

    setWeatherStatus('Retrieving weather from Open-Meteo...');

    api.post('/weather/district', {
      region,
      prediction_date: predictionDate
    })
      .then(response => {
        if (!active) return;

        const weather = response.data;

        setForm(previous => ({
          ...previous,
          temperature: weather.temperature,
          rainfall: weather.rainfall,
          humidity: weather.humidity
        }));

        setWeatherStatus(
          `${weather.weather_type} weather loaded for ${weather.weather_location || region}`
        );
      })
      .catch(error => {
        if (!active) return;

        setWeatherStatus(
          error.response?.data?.detail ||
          'Weather retrieval failed. Enter values manually.'
        );
      });

    return () => {
      active = false;
    };
  }, [region, predictionDate, setForm]);

  return weatherStatus;
}

const icon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});
const money = (n) =>
  "LKR " +
  Number(n || 0).toLocaleString(undefined, { maximumFractionDigits: 2 });

const getErrorMessage = (error) => {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg || JSON.stringify(item))
      .join(", ");
  }

  if (detail && typeof detail === "object") {
    return JSON.stringify(detail);
  }

  return error.message || "Something went wrong.";
};


const getBaseCropName = (name) =>
  String(name || "")
    .replace(/\s*\(\s*rs\s*\/[^)]*\)\s*$/i, "")
    .trim();

const BANANA_VARIETIES = [
  "banana",
  "seeni",
  "kolikuttu",
  "ambul",
  "anamalu",
];

const getCropGroup = (name, category) => {
  const base = getBaseCropName(name);

  if (
    category === "Fruit" &&
    BANANA_VARIETIES.includes(base.toLowerCase())
  ) {
    return "Banana";
  }

  return base;
};

const getCropGroups = (crops, category) => [
  ...new Set(
    crops
      .filter((c) => c.category === category)
      .map((c) => getCropGroup(c.name, category))
  ),
];

const getCropVarieties = (crops, group, category) =>
  crops.filter(
    (c) =>
      c.category === category &&
      getCropGroup(c.name, category) === group
  );

function Shell({ children }) {
  return (
    <div className="shell">
      <aside>
        <div className="brand">
          <Leaf />{" "}
          <span>
            <b>CropWise</b>
            <small>Market intelligence</small>
          </span>
        </div>
        <nav>
          <NavLink to="/dashboard">
            <LayoutDashboard />
            Dashboard
          </NavLink>
          <NavLink to="/prediction">
            <TrendingUp />
            Price prediction
          </NavLink>
          <NavLink to="/recommendations">
            <MapPinned />
            Market recommendation
          </NavLink>
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-mark"><Sprout size={17} />
            <span><b>Grown with insight</b><small>Supporting Sri Lankan farmers</small></span>
          </div>
          <p className="side-note">Smarter selling decisions ┬╖ Sri Lanka</p>
        </div>
      </aside>
      <main>
        <header className="topbar">
          <span className="topbar-label">SRI LANKA ┬╖ AGRICULTURE INTELLIGENCE</span>
          <span className="topbar-status"><i /> Smart market decisions</span>
        </header>
        {children}
        <footer>
          Decision-support estimates only. Verify market prices and costs before
          selling.
        </footer>
      </main>
    </div>
  );
}
function MapView({ items }) {
  return (
    <div className="map">
      <MapContainer
        center={[7.8731, 80.7718]}
        zoom={7}
        style={{ height: "100%", width: "100%" }}
      >
        <TileLayer
          attribution="┬⌐ OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {items.map((x) => (
          <Marker
            key={x.id || x.market_id}
            position={[x.latitude, x.longitude]}
            icon={icon}
          >
            <Popup>{x.name || x.market_name}</Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
function Dashboard() {
  const [markets, setMarkets] = useState([]);
  const [fuel, setFuel] = useState({});

  useEffect(() => {
    api.get("/markets").then((r) => setMarkets(r.data.items || [])).catch(() => {});
    api.get("/fuel/current").then((r) => setFuel(r.data)).catch(() => {});
  }, []);

  return (
    <div className="page dashboard-page">
      <section className="hero-banner">
        <img src="/cropwise-hero.png" alt="Lush tropical fruit farm at sunrise" />
        <div className="hero-shade" />
        <div className="hero-copy">
          <span className="hero-kicker">CROPWISE ┬╖ SRI LANKA</span>
          <h1>Grow smarter.<br />Sell with confidence.</h1>
          <p>Understand crop prices, explore nearby markets and make informed selling decisions.</p>
          <div className="hero-actions">
            <NavLink className="hero-button" to="/prediction">Explore crop prices <ArrowUpRight size={17} /></NavLink>
            <NavLink className="hero-link" to="/recommendations">Find the best market</NavLink>
          </div>
        </div>
        <div className="hero-caption"><span /> Better decisions from farm to market</div>
      </section>

      <div className="section-heading">
        <div><p className="eyebrow">YOUR MARKET AT A GLANCE</p><h2>TodayΓÇÖs overview</h2></div>
        <span className="section-note">Tools for confident selling</span>
      </div>

      <div className="insight-grid">
        <article className="insight-card">
          <div className="insight-icon"><MapPin size={19} /></div>
          <div><span>Markets covered</span><strong>{markets.length || "ΓÇö"}</strong><small>Across Sri Lanka</small></div>
        </article>
        <article className="insight-card">
          <div className="insight-icon amber"><Fuel size={19} /></div>
          <div><span>Diesel reference price</span><strong>{fuel.price_lkr_per_litre ? money(fuel.price_lkr_per_litre) : "Loading"}</strong><small>Per litre ┬╖ verify before travel</small></div>
        </article>
        <article className="insight-card">
          <div className="insight-icon mint"><TrendingUp size={19} /></div>
          <div><span>Decision support</span><strong>Price + profit</strong><small>Compare value beyond price alone</small></div>
        </article>
      </div>

      <section className="action-grid">
        <NavLink to="/prediction" className="action-card prediction-action">
          <div className="action-icon"><TrendingUp size={21} /></div>
          <div><span className="action-label">01 ┬╖ PRICE INSIGHTS</span><h3>Predict crop prices</h3><p>Estimate a cropΓÇÖs price using its region, date and weather conditions.</p><b>Start a prediction <ArrowUpRight size={16} /></b></div>
        </NavLink>
        <NavLink to="/recommendations" className="action-card market-action">
          <div className="action-icon"><MapPinned size={21} /></div>
          <div><span className="action-label">02 ┬╖ PROFIT PLANNING</span><h3>Choose your market</h3><p>Compare market prices, travel distance and estimated transport costs.</p><b>Compare markets <ArrowUpRight size={16} /></b></div>
        </NavLink>
      </section>

      <section className="panel map-panel">
        <div className="panel-heading"><div><p className="eyebrow">ISLANDWIDE COVERAGE</p><h2>Explore market locations</h2><p className="muted">View the markets included in the CropWise recommendation service.</p></div><span className="map-count">{markets.length} locations</span></div>
        <MapView items={markets} />
      </section>
    </div>
  );
}

function Prediction() {
  const [crops, setCrops] = useState([]),
    [form, setForm] = useState({
      crop: "",
      crop_category: "Fruit",
      region: "Colombo",
      prediction_date: new Date().toISOString().slice(0, 10),
      temperature: 28,
      rainfall: 0,
      humidity: 70,
      yield_impact: 0,
    }),
    [result, setResult] = useState(null),
    [explanation, setExplanation] = useState(null),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const weatherStatus = useAutomaticWeather(
  form.region,
  form.prediction_date,
  setForm
);
  useEffect(() => {
    api
      .get("/crops")
      .then((r) => {
        setCrops(r.data.items);
        if (r.data.items.length)
          setForm((f) => ({
            ...f,
            crop: r.data.items[0].name,
            crop_category: r.data.items[0].category,
          }));
      })
      .catch((e) => setError(e.message));
  }, []);
  const list = crops.filter((c) => c.category === form.crop_category);
  const cropGroups = getCropGroups(crops, form.crop_category);
  const selectedCropGroup = getCropGroup(form.crop, form.crop_category);
  const cropVarieties = getCropVarieties(
    crops,
    selectedCropGroup,
    form.crop_category
  );
  const change = (k, v) => setForm((f) => ({ ...f, [k]: v }));


  async function submit(e) {
    e.preventDefault();

    setError("");
    setResult(null);
    setExplanation(null);
    setBusy(true);

    try {
      const payload = {
        ...form,
        temperature: Number(form.temperature),
        rainfall: Number(form.rainfall),
        humidity: Number(form.humidity),
        yield_impact: Number(form.yield_impact),
      };

      const response = await api.post(
        "/predictions/predict",
        payload
      );

      setResult(response.data);

      // Get SHAP prediction explanation
      try {
        const explainResponse = await api.post(
          "/predictions/explain",
          payload
        );

        setExplanation(explainResponse.data);

      } catch (explainError) {
        console.error(
          "Prediction explanation failed:",
          explainError
        );

        setExplanation(null);
      }

    } catch (e) {
      setError(getErrorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page">
      <p className="eyebrow">MACHINE LEARNING</p>
      <h1>Crop price prediction</h1>
      <div className="columns">
        <form className="panel form" onSubmit={submit}>
          <h2>Prediction details</h2>
          <label>
            Category
            <select
              value={form.crop_category}
              onChange={(e) => {
                const c = e.target.value;
                setForm((f) => ({
                  ...f,
                  crop_category: c,
                  crop: crops.find((x) => x.category === c)?.name || "",
                }));
              }}
            >
              <option>Fruit</option>
              <option>Vegetable</option>
            </select>
          </label>
          <label>
            {form.crop_category === "Fruit" ? "Fruit" : "Vegetable"}
            <select
              value={selectedCropGroup}
              onChange={(e) => {
                const varieties = getCropVarieties(
                  crops,
                  e.target.value,
                  form.crop_category
                );
                change("crop", varieties[0]?.name || "");
              }}
            >
              {cropGroups.map((group) => (
                <option key={group} value={group}>
                  {group}
                </option>
              ))}
            </select>
          </label>

          {cropVarieties.length > 1 && (
            <label>
              Select variety / price type
              <select
                value={form.crop}
                onChange={(e) => change("crop", e.target.value)}
              >
                {cropVarieties.map((x) => (
                  <option key={x.name} value={x.name}>
                    {x.name}
                  </option>
                ))}
              </select>
            </label>
          )}
          <label>
            Region
            <select
              value={form.region}
              onChange={(e) => change("region", e.target.value)}
            >
              {[
                "Ampara",
                "Anuradhapura",
                "Badulla",
                "Batticaloa",
                "Colombo",
                "Galle",
                "Gampaha",
                "Hambantota",
                "Jaffna",
                "Kalutara",
                "Kandy",
                "Kegalle",
                "Kilinochchi",
                "Kurunegala",
                "Mannar",
                "Matale",
                "Matara",
                "Monaragala",
                "Mullaittivu",
                "Nuwara Eliya",
                "Polonnaruwa",
                "Puttalam",
                "Ratnapura",
                "Trincomalee",
                "Vavuniya",
              ].map((x) => (
                <option key={x} value={x}>
                  {x}
                </option>
              ))}
            </select>
          </label>
          <label>
            Prediction date
            <input
              type="date"
              value={form.prediction_date}
              onChange={(e) => change("prediction_date", e.target.value)}
            />
          </label>
          <div className="alert">
              {weatherStatus}
          </div>

          <div className="two">
            {[
              ["temperature", "Temperature ┬░C"],
              ["rainfall", "Rainfall mm"],
              ["humidity", "Humidity %"],
              ["yield_impact", "Yield impact"],
            ].map(([k, l]) => (
  <label key={k}>
                {l}
                <input
                  type="number"
                  step=".1"
                  value={form[k]}
                  onChange={(e) => change(k, e.target.value)}
                />
              </label>
            ))}
          </div>
          <button type="submit" disabled={busy}>
              {busy ? "Predicting..." : "Predict price"}
          </button>
        </form>
        <section className="panel">
          <h2>Prediction result</h2>
          {error && <div className="alert">{error}</div>}
          {result ? (
            <>
              <span className={result.is_demo_fallback ? "tag warn" : "tag"}>
                {result.model_name}
              </span>
              <p className="muted">Estimated price per kg</p>
              <h1 className="price">
                {money(result.predicted_price_lkr_per_kg)}
              </h1>
              <p>
                {result.crop} ┬╖ {result.region}
              </p>
              <div className="alert">{result.note}</div>
                {/* SHAP Prediction Explainability */}
                {explanation && (
                  <div className="panel recommendation-explanation">
                    <p className="eyebrow">PREDICTION EXPLAINABILITY</p>

                    <h2>Why was this price predicted?</h2>

                    <p className="muted">
                      The SHAP TreeExplainer identifies how individual
                      features contribute to the predicted crop price.
                    </p>

                    <div className="insight-grid">
                      <article className="insight-card">
                        <span>Base value</span>
                        <strong>
                          {money(explanation.base_value_lkr_per_kg)}
                        </strong>
                        <small>Model baseline prediction</small>
                      </article>

                      <article className="insight-card">
                        <span>Predicted price</span>
                        <strong>
                          {money(explanation.predicted_price_lkr_per_kg)}
                        </strong>
                        <small>Estimated price per kg</small>
                      </article>
                    </div>

                    <h3>Top influential features</h3>

                    {explanation.top_features?.map((feature, index) => (
                      <article className="insight-card" key={feature.feature}>
                        <span>
                          {index + 1}. {feature.feature.replaceAll("_", " ")}
                        </span>

                        <strong>
                          {Number(feature.shap_value).toFixed(4)}
                        </strong>

                        <small>
                          {feature.impact === "increases_predicted_price"
                            ? "Increases predicted price"
                            : feature.impact === "decreases_predicted_price"
                            ? "Decreases predicted price"
                            : "No significant impact"}
                        </small>
                      </article>
                    ))}

                    <p className="muted">
                      Explanation method: {explanation.explanation_method}
                    </p>

                    <p className="muted">
                      SHAP values explain model contributions. They do not
                      establish causal relationships.
                    </p>
                  </div>
                )}



            </>
          ) : (
            <p className="muted">Submit the form to see a price estimate.</p>
          )}
        </section>
      </div>
    </div>
  );
}
function Recommendations() {
  const [crops, setCrops] = useState([]),
    [form, setForm] = useState({
      crop: "",
      crop_category: "Fruit",
      region: "Colombo",
      prediction_date: new Date().toISOString().slice(0, 10),
      temperature: 28,
      rainfall: 0,
      humidity: 70,
      yield_impact: 0,
      quantity_kg: 1000,
      origin_latitude: 6.9271,
      origin_longitude: 79.8612,
      vehicle_efficiency_kmpl: 8,
      other_costs_lkr: 0,
    }),
    [data, setData] = useState(null),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);

    const weatherStatus = useAutomaticWeather(
  form.region,
  form.prediction_date,
  setForm
);
  useEffect(() => {
    api
      .get("/crops")
      .then((r) => {
        setCrops(r.data.items);
        if (r.data.items.length)
          setForm((f) => ({
            ...f,
            crop: r.data.items[0].name,
            crop_category: r.data.items[0].category,
          }));
      })
      .catch((e) => setError(e.message));
  }, []);
  const list = crops.filter((c) => c.category === form.crop_category);
  const cropGroups = getCropGroups(crops, form.crop_category);
  const selectedCropGroup = getCropGroup(form.crop, form.crop_category);
  const cropVarieties = getCropVarieties(
    crops,
    selectedCropGroup,
    form.crop_category
  );
  const ch = (k, v) => setForm((f) => ({ ...f, [k]: v }));

const [originQuery, setOriginQuery] = useState("");
const [originResults, setOriginResults] = useState([]);
const [originStatus, setOriginStatus] = useState("");

async function searchOrigin() {
  if (originQuery.trim().length < 2) {
    setOriginStatus("Enter at least 2 characters.");
    return;
  }

  try {
    setOriginStatus("Searching...");
    setOriginResults([]);

    const response = await api.get("/location/search", {
      params: { q: originQuery }
    });

    setOriginResults(response.data.items || []);

    setOriginStatus(
      response.data.items.length
        ? "Select your location."
        : "No locations found."
    );
  } catch (error) {
    setOriginStatus(getErrorMessage(error));
  }
}

function selectOrigin(location) {
  setForm(previous => ({
    ...previous,
    origin_latitude: location.latitude,
    origin_longitude: location.longitude
  }));

  setOriginQuery(
    `${location.name}, ${location.district || ""}, Sri Lanka`
  );

  setOriginResults([]);
  setOriginStatus("Coordinates updated successfully.");
}


async function submit(e) {
  e.preventDefault();

  // Clear previous results and errors
  setError("");
  setData(null);

  // Validate quantity
  const quantity = Number(form.quantity_kg);

  if (!Number.isFinite(quantity) || quantity <= 0) {
    setError("Quantity must be greater than 0 kg.");
    return;
  }

  setBusy(true);

  try {
    const p = { ...form };

    [
      "temperature",
      "rainfall",
      "humidity",
      "yield_impact",
      "quantity_kg",
      "origin_latitude",
      "origin_longitude",
      "vehicle_efficiency_kmpl",
      "other_costs_lkr",
    ].forEach((k) => (p[k] = Number(p[k])));

    const response = await api.post("/recommendations", p);

    setData(response.data);

  } catch (e) {
    setData(null);
    setError(getErrorMessage(e));

  } finally {
    setBusy(false);
  }
}

  return (
    <div className="page">
      <p className="eyebrow">PROFIT OPTIMIZATION</p>
      <h1>Find your best market</h1>
      <div className="columns">
        <form className="panel form" onSubmit={submit}>
          <h2>Farmer and crop details</h2>
          <label>
            Category
            <select
              value={form.crop_category}
              onChange={(e) => {
                const c = e.target.value;
                setForm((f) => ({
                  ...f,
                  crop_category: c,
                  crop: crops.find((x) => x.category === c)?.name || "",
                }));
              }}
            >
              <option>Fruit</option>
              <option>Vegetable</option>
            </select>
          </label>
          <label>
            {form.crop_category === "Fruit" ? "Fruit" : "Vegetable"}
            <select
              value={selectedCropGroup}
              onChange={(e) => {
                const varieties = getCropVarieties(
                  crops,
                  e.target.value,
                  form.crop_category
                );
                ch("crop", varieties[0]?.name || "");
              }}
            >
              {cropGroups.map((group) => (
                <option key={group} value={group}>
                  {group}
                </option>
              ))}
            </select>
          </label>

          {cropVarieties.length > 1 && (
            <label>
              Select variety / price type
              <select
                value={form.crop}
                onChange={(e) => ch("crop", e.target.value)}
              >
                {cropVarieties.map((x) => (
                  <option key={x.name} value={x.name}>
                    {x.name}
                  </option>
                ))}
              </select>
            </label>
          )}

          <label>
            Farm region
            <select
              value={form.region}
              onChange={(e) => ch("region", e.target.value)}
            >
              {[
                "Ampara", "Anuradhapura", "Badulla", "Batticaloa",
                "Colombo", "Galle", "Gampaha", "Hambantota",
                "Jaffna", "Kalutara", "Kandy", "Kegalle",
                "Kilinochchi", "Kurunegala", "Mannar", "Matale",
                "Matara", "Monaragala", "Mullaittivu",
                "Nuwara Eliya", "Polonnaruwa", "Puttalam",
                "Ratnapura", "Trincomalee", "Vavuniya"
              ].map((region) => (
                <option key={region} value={region}>
                  {region}
                </option>
              ))}
            </select>
          </label>

        {/* Location Search starts here */}

        <label>
          Farm origin location
          <input
            type="text"
            value={originQuery}
            placeholder="Search Colombo, Kandy, Galle..."
            onChange={(e) => setOriginQuery(e.target.value)}
          />
        </label>

        <button type="button" onClick={searchOrigin}>
          Search location
        </button>

        {originStatus && (
          <div className="alert">{originStatus}</div>
        )}

        {originResults.map((location, index) => (
          <button
            type="button"
            key={`${location.name}-${index}`}
            onClick={() => selectOrigin(location)}
          >
            {location.name}, {location.district || location.region || "Sri Lanka"}
          </button>
        ))}


          {[
            ["quantity_kg", "Quantity (kg)"],
            ["origin_latitude", "Origin latitude"],
            ["origin_longitude", "Origin longitude"],
            ["vehicle_efficiency_kmpl", "Vehicle efficiency (km/L)"],
            ["other_costs_lkr", "Other costs (LKR)"],
            ["temperature", "Temperature ┬░C"],
            ["rainfall", "Rainfall mm"],
            ["humidity", "Humidity %"],
            ["yield_impact", "Yield impact"],
          ].map(([k, l]) => (
  <label key={k}>
              {l}
              <input
                type="number"
                step="any"
                value={form[k]}
                onChange={(e) => ch(k, e.target.value)}
              />
            </label>
          ))}
          <label>
            Prediction date
            <input
              type="date"
              value={form.prediction_date}
              onChange={(e) => ch("prediction_date", e.target.value)}
            />
          </label>
          <div className="alert">
            {weatherStatus}
          </div>
          <button disabled={busy}>
            {busy ? "Comparing..." : "Recommend best market"}
          </button>
        </form>
        <section className="panel">
          <h2>Market recommendation</h2>
          {error && <div className="alert">{error}</div>}
          {data && (
            <>
              <div className="tag">Top estimated profit</div>
              <h2>{data.best_market?.market_name}</h2>
              <h1 className="price">
                {money(data.best_market?.estimated_net_profit_lkr)}
              </h1>
              <p className="muted">
                Estimated net profit ┬╖ {data.quantity_kg} kg
              </p>

          {/* Recommendation Explainability */}
          {data.recommendation_explanation && (
            <div className="panel recommendation-explanation">
              <p className="eyebrow">DECISION EXPLAINABILITY</p>
              <h2>Why this market was recommended</h2>

              <p className="muted">
                {data.recommendation_explanation.summary}
              </p>

              <h3>Profit factors breakdown</h3>

              <div className="insight-grid">
                {data.recommendation_explanation.factors.map((factor) => (
                  <article className="insight-card" key={factor.factor}>
                    <div>
                      <span>
                        {factor.factor.replaceAll("_", " ")}
                      </span>

                      <strong>
                        {Number(factor.value).toLocaleString(undefined, {
                          maximumFractionDigits: 2
                        })}{" "}
                        {factor.unit}
                      </strong>

                      <small>{factor.explanation}</small>
                    </div>
                  </article>
                ))}
              </div>

              {data.recommendation_explanation.comparison && (
                <div className="alert">
                  <h3>Best market vs Runner-up</h3>

                  <p>
                    Runner-up:{" "}
                    <b>
                      {data.recommendation_explanation.comparison.runner_up_market}
                    </b>
                  </p>

                  <p>
                    Runner-up profit:{" "}
                    <b>
                      {money(
                        data.recommendation_explanation.comparison.runner_up_net_profit_lkr
                      )}
                    </b>
                  </p>

                  <p>
                    Profit advantage:{" "}
                    <b>
                      {money(
                        data.recommendation_explanation.comparison.profit_difference_lkr
                      )}
                    </b>
                  </p>

                  <p>
                    {data.recommendation_explanation.comparison.explanation}
                  </p>
                </div>
              )}

              <h3>Market profit ranking</h3>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Rank</th>
                      <th>Market</th>
                      <th>Net profit</th>
                      <th>Difference from best</th>
                    </tr>
                  </thead>

                  <tbody>
                    {data.recommendation_explanation.market_comparison.map(
                      (market) => (
                        <tr key={market.rank}>
                          <td>{market.rank}</td>
                          <td>{market.market_name}</td>
                          <td>
                            {money(market.estimated_net_profit_lkr)}
                          </td>
                          <td>
                            {money(market.difference_from_best_lkr)}
                          </td>
                        </tr>
                      )
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}

              <div className="alert">
                {data.disclaimer}
                <br />
                Fuel price: {money(data.fuel.price_lkr_per_litre)} per litre
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Market</th>
                      <th>Price/kg</th>
                      <th>Distance</th>
                      <th>Fuel cost</th>
                      <th>Net profit</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.recommendations.map((m, i) => (
                      <tr key={m.market_id || m.market_name}>
                        <td>
                          {i + 1}. {m.market_name}
                          {m.is_demo_fallback ? " (demo)" : ""}
                        </td>
                        <td>{money(m.predicted_price_lkr_per_kg)}</td>
                        <td>{m.distance.distance_km.toFixed(1)} km</td>
                        <td>{money(m.transport.fuel_cost_lkr)}</td>
                        <td>
                          <b>{money(m.estimated_net_profit_lkr)}</b>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <MapView items={data.recommendations} />
            </>
          )}
          {!data && !error && (
            <p className="muted">
              Enter your crop, quantity and origin coordinates to compare
              markets.
            </p>
          )}
        </section>
      </div>
    </div>
  );
}
export default function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/prediction" element={<Prediction />} />
        <Route path="/recommendations" element={<Recommendations />} />
        <Route path="*" element={<Navigate to="/dashboard" />} />
      </Routes>
    </Shell>
  );
}