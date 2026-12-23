const card = document.getElementById('christmasCard');
const openButton = document.getElementById('openButton');

function toggleCard() {
  const isOpen = card.classList.toggle('open');
  openButton.textContent = isOpen ? 'Close your Christmas card' : 'Open your Christmas card';
}

openButton.addEventListener('click', toggleCard);
card.addEventListener('click', (event) => {
  if (event.target.closest('button')) return;
  toggleCard();
});
