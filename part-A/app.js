// The page content comes from JSON files. Text is added with textContent, not innerHTML,
// so strange characters in a JSON file can never inject HTML into the page.
const params = new URLSearchParams(location.search);
const slug = (params.get("product") || "classic-cold-brew").replace(/[^a-z0-9-]/g, "");
const $ = id => document.getElementById(id);

function make(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text || "";
  if (className) node.className = className;
  return node;
}

function addAll(id, items, build) {
  items.forEach(item => $(id).appendChild(build(item)));
}

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(url + " not found");
  return res.json();
}

// The banner shows only between "start" and "end" in offer.json.
// To test, open the page with ?date=2027-01-05 to pretend it is another day.
async function showBanner() {
  const offer = await loadJson("offer.json");
  const fakeDate = params.get("date");
  const now = fakeDate ? new Date(fakeDate + "T12:00:00+05:30") : new Date();
  if (now >= new Date(offer.start) && now <= new Date(offer.end)) {
    $("banner").textContent = offer.text;
    $("banner").hidden = false;
  }
}

function render(p) {
  document.title = p.name + " | Daily Brew";
  $("name").textContent = p.name;
  $("variant").textContent = p.variant;
  $("tagline").textContent = p.tagline;
  $("price").textContent = "₹" + p.price;
  $("mrp").textContent = "₹" + p.mrp;
  $("off").textContent = Math.round((1 - p.price / p.mrp) * 100) + "% off";
  $("ingredients").textContent = p.ingredients;
  $("packs").style.background = p.tint;

  for (let i = 0; i < p.pack; i++) {
    const bottle = make("div", "", "bottle");
    bottle.style.setProperty("--c", p.color);
    $("packs").appendChild(bottle);
  }
  addAll("chips", p.chips, text => make("li", text));
  addAll("benefits", p.benefits, b => {
    const li = make("li");
    li.append(make("b", b.title), make("span", b.text));
    return li;
  });
  addAll("serve", p.serve, step => make("li", step));
  addAll("faqs", p.faqs, f => {
    const box = make("details");
    box.append(make("summary", f.q), make("p", f.a));
    return box;
  });
  addAll("reviews", p.reviews, r => {
    const box = make("div", "", "review");
    box.append(make("b", r.name + " · " + "★".repeat(r.stars)), make("p", r.text));
    return box;
  });

  const total = p.reviews.reduce((sum, r) => sum + r.stars, 0);
  $("rating").textContent = (total / p.reviews.length).toFixed(1) + " out of 5 from " + p.reviews.length + " reviews";
  $("add").onclick = () => { $("added").textContent = "Added to cart"; };
}

showBanner().catch(e => console.log("No banner:", e.message));
loadJson("products/" + slug + ".json")
  .then(render)
  .catch(() => { $("page").textContent = "We couldn't find that product."; });