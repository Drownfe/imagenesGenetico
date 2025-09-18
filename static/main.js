// main.js
// Controla el envío del formulario y el refresco del estado

const form = document.getElementById("form-config");
const btnStop = document.getElementById("btn-stop");
const statusMessage = document.getElementById("status-message");
const statusGen = document.getElementById("status-generation");
const statusFit = document.getElementById("status-fitness");
const barFill = document.getElementById("bar-fill");
const bestImg = document.getElementById("best-img");
let pollTimer = null;

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(form).entries());
  data.width = +data.width; data.height = +data.height;
  data.pop_size = +data.pop_size; data.generations = +data.generations;
  data.mutation_rate = +data.mutation_rate; data.elite_frac = +data.elite_frac;
  data.report_every = +data.report_every; data.noise_sigma = +data.noise_sigma;

  await fetch("/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  if (pollTimer) clearInterval(pollTimer);
  pollTimer = setInterval(pollStatus, 500);
});

btnStop.addEventListener("click", async()=>{
  await fetch("/stop",{method:"POST"});
});

async function pollStatus(){
  const res = await fetch("/status"); const st = await res.json();
  statusMessage.textContent = st.message;
  statusGen.textContent = st.generation;
  statusFit.textContent = st.best_fitness?.toFixed(2) || "—";
  barFill.style.width = Math.min(100,(st.generation/1000)*100)+"%";
  bestImg.src = "/best_image?ts="+Date.now();
  if(!st.running){clearInterval(pollTimer); pollTimer=null;}
}
