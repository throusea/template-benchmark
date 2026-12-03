(() => {
  const charts = JSON.parse(document.getElementById("series-data").textContent);

  function range(low, high) {
    const pad = low === high ? Math.max(1, Math.abs(low) * 0.05) : (high - low) * 0.08;
    return [low - pad, high + pad];
  }

  function plot(canvas, chart) {
    const context = canvas.getContext("2d");
    if (!context) return;
    const controls = [...canvas.parentElement.querySelectorAll("input[data-series]")];

    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const [, , , points] of chart.series) {
      for (const [x, y] of points) {
        minX = Math.min(minX, x);
        maxX = Math.max(maxX, x);
        minY = Math.min(minY, y);
        maxY = Math.max(maxY, y);
      }
    }

    function draw() {
      const { width, height } = canvas.getBoundingClientRect();
      if (!width || !height) return;
      const ratio = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
      context.setTransform(ratio, 0, 0, ratio, 0, 0);

      const left = 58, right = width - 20, top = 22, bottom = height - 48;
      let [x0, x1] = range(minX, maxX);
      let [y0, y1] = range(minY, maxY);
      if (chart.error_axis) {
        y0 = 0;
        if (minX !== maxX) [x0, x1] = [minX, maxX];
      }
      if (chart.equal_scale) {
        // A unit of x is drawn at the same size as a unit of y.
        const unit = Math.max((x1 - x0) / (right - left), (y1 - y0) / (bottom - top));
        const padX = (unit * (right - left) - (x1 - x0)) / 2;
        const padY = (unit * (bottom - top) - (y1 - y0)) / 2;
        x0 -= padX; x1 += padX;
        y0 -= padY; y1 += padY;
      }
      const x = (value) => left + (value - x0) / (x1 - x0) * (right - left);
      const y = (value) => bottom - (value - y0) / (y1 - y0) * (bottom - top);
      const tickText = (value) => Number(value.toPrecision(3)).toString();
      const segment = (xStart, yStart, xEnd, yEnd) => {
        context.beginPath();
        context.moveTo(xStart, yStart);
        context.lineTo(xEnd, yEnd);
        context.stroke();
      };

      context.strokeStyle = "#d5dde7";
      context.fillStyle = "#465769";
      context.font = "12px system-ui, sans-serif";
      context.textAlign = "right";
      context.textBaseline = "middle";
      for (let tick = 0; tick <= 4; tick++) {
        const value = y0 + (y1 - y0) * tick / 4;
        segment(left, y(value), right, y(value));
        context.fillText(tickText(value), left - 8, y(value));
      }
      segment(left, top, left, bottom);
      context.fillText(chart.y_label, left - 8, 8);
      context.textAlign = "center";
      const count = Math.max(2, Math.floor((right - left) / 85));
      if (chart.integer_x) {
        const points = chart.series[0][3];
        const ticks = Math.min(points.length, count);
        for (let tick = 0; tick < ticks; tick++) {
          const index = ticks === 1 ? 0 : Math.round(tick * (points.length - 1) / (ticks - 1));
          const value = points[index][0];
          context.fillText(value, x(value), bottom + 14);
        }
      } else {
        for (let tick = 0; tick < count; tick++) {
          const value = x0 + (x1 - x0) * tick / (count - 1);
          context.fillText(tickText(value), x(value), bottom + 14);
        }
      }
      context.fillText(chart.x_label, (left + right) / 2, height - 12);

      context.lineJoin = "round";
      context.lineWidth = 2.5;
      chart.series.forEach(([, color, dash, points], index) => {
        if (!controls[index].checked) return;
        context.strokeStyle = context.fillStyle = color;
        context.setLineDash(dash);
        context.beginPath();
        points.forEach(([px, py], pointIndex) => {
          if (pointIndex === 0) context.moveTo(x(px), y(py));
          else context.lineTo(x(px), y(py));
        });
        context.stroke();
        if (points.length <= 24) {
          for (const [px, py] of points) {
            context.beginPath();
            context.arc(x(px), y(py), index === 0 ? 4 : 2.5, 0, 2 * Math.PI);
            context.fill();
          }
        }
      });
    }

    controls.forEach((input) => input.addEventListener("change", draw));
    new ResizeObserver(draw).observe(canvas);
    draw();
  }

  document.querySelectorAll("canvas[data-chart]").forEach((canvas) => plot(canvas, charts[canvas.dataset.chart]));
})();
