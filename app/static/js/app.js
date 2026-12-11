document.querySelectorAll(".flash-close").forEach((button) => {
  button.addEventListener("click", () => button.closest(".flash").remove());
});

document.querySelectorAll(".flash").forEach((flash) => {
  window.setTimeout(() => {
    if (flash.isConnected) flash.classList.add("flash-hiding");
  }, 6000);
});

const sessionForm = document.querySelector("form[data-rate]");
if (sessionForm) {
  const rate = Number(sessionForm.dataset.rate);
  const energyInput = sessionForm.querySelector('[name="energy_kwh"]');
  const estimateText = document.getElementById("cost-estimate");
  const applyEstimate = document.getElementById("apply-cost-estimate");
  const costInput = sessionForm.querySelector('[name="total_cost"]');

  if (Number.isFinite(rate) && rate > 0) {
    const formatRupees = (value) =>
      new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2,
      }).format(value);

    const updateEstimate = () => {
      const energy = Number(energyInput.value);
      if (!Number.isFinite(energy) || energy <= 0) {
        estimateText.textContent = `Estimate: ${formatRupees(rate)} per kWh.`;
        applyEstimate.hidden = true;
        return;
      }
      const estimate = energy * rate;
      estimateText.textContent = `Estimated cost: ${formatRupees(estimate)} (${energy} kWh × ${formatRupees(rate)}/kWh).`;
      applyEstimate.hidden = false;
      applyEstimate.dataset.estimate = estimate.toFixed(2);
    };

    energyInput.addEventListener("input", updateEstimate);
    applyEstimate.addEventListener("click", () => {
      costInput.value = applyEstimate.dataset.estimate;
      costInput.focus();
    });
    updateEstimate();
  }
}
