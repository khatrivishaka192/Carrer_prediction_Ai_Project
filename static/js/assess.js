// Selected items
const selected = { skill: [], interest: [] };

function goStep(n) {
  if (n === 2 && !validateStep1()) return;
  if (n === 3 && selected.skill.length === 0) {
    alert('Please select at least one skill before continuing.');
    return;
  }
  document.querySelectorAll('.form-step').forEach(s => s.classList.add('d-none'));
  document.getElementById('step' + n).classList.remove('d-none');

  document.querySelectorAll('.step-item').forEach((el, i) => {
    el.classList.toggle('active', i + 1 === n);
  });
}

function validateStep1() {
  const age = parseInt(document.getElementById('age').value);
  if (isNaN(age) || age < 16 || age > 60) {
    alert('Please enter a valid age between 16 and 60.');
    return false;
  }
  return true;
}

function toggleTag(el, type) {
  const val = el.dataset.value;
  const idx = selected[type].indexOf(val);
  if (idx === -1) {
    selected[type].push(val);
    el.classList.add('selected');
  } else {
    selected[type].splice(idx, 1);
    el.classList.remove('selected');
  }
  document.getElementById(type + 'Count').textContent = selected[type].length;
}

function filterItems(inputId, gridId) {
  const query = document.getElementById(inputId).value.toLowerCase();
  document.querySelectorAll('#' + gridId + ' .tag-item').forEach(tag => {
    const match = tag.dataset.value.toLowerCase().includes(query);
    tag.style.display = match ? '' : 'none';
  });
}

async function submitForm() {
  if (selected.interest.length === 0) {
    alert('Please select at least one interest.');
    return;
  }

  const btnText = document.getElementById('btnText');
  const spinner = document.getElementById('btnSpinner');
  btnText.textContent = 'Analysing...';
  spinner.classList.remove('d-none');

  const payload = {
    age: parseInt(document.getElementById('age').value),
    education: document.getElementById('education').value,
    skills: selected.skill,
    interests: selected.interest
  };

  try {
    const resp = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (data.error) {
      alert(data.error);
      btnText.textContent = '🚀 Analyse My Career';
      spinner.classList.add('d-none');
      return;
    }
    // Redirect to results page
    window.location.href = '/result';
  } catch (err) {
    alert('An error occurred. Please try again.');
    btnText.textContent = '🚀 Analyse My Career';
    spinner.classList.add('d-none');
  }
}
