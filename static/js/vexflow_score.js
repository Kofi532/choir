document.addEventListener("DOMContentLoaded", function () {

  // Safety check
  if (!window.Vex) {
    console.error("VexFlow not loaded");
    return;
  }

  const { Factory, Renderer } = Vex.Flow;

  // Create renderer
  const vf = new Factory({
    renderer: {
      elementId: 'output',
      backend: Renderer.Backends.SVG,
      width: 700,
      height: 200
    }
  });

  const score = vf.EasyScore();
  const system = vf.System({
    x: 10,
    y: 40,
    width: 650
  });

  // ===== ADD STAVE & NOTES =====
  system.addStave({
    voices: [
      score.voice(
        score.notes(
          'C#5/q, B4/q, A4/q, G#4/q',
          { stem: 'up' }
        )
      ),
      score.voice(
        score.notes(
          'C#4/h, C#4/h',
          { stem: 'down' }
        )
      )
    ]
  })
  .addClef('treble')
  .addTimeSignature('4/4');

  // Draw everything
  vf.draw();
});
