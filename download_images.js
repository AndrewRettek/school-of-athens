(async () => {
  const jobs = [
    ['diogenes', '5161de50-84dc-4e12-9866-4704102b2a94'],
    ['herodotus', '73bf2447-7bd1-4e2d-9ae2-2c12b0a12e7f'],
    ['epicurus', '63def101-1314-40bf-929a-d682a00fffa7'],
    ['heraclitus', 'f64450e6-17c6-4a9e-9c7a-144feb6754a7'],
    ['aristotle', '48e464e1-9db4-4682-a1a1-d4d734626088'],
    ['socrates', '9fb586e5-78bf-4d32-9663-863b88e644a5']
  ];
  for (const [name, id] of jobs) {
    for (let i = 0; i < 4; i++) {
      const url = `https://cdn.midjourney.com/${id}/0_${i}.png`;
      const resp = await fetch(url);
      const blob = await resp.blob();
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `${name}_${i+1}.png`;
      a.click();
      URL.revokeObjectURL(a.href);
      console.log(`Downloaded: ${name}_${i+1}.png`);
      await new Promise(r => setTimeout(r, 1000));
    }
  }
  console.log('All 24 images downloaded!');
})();