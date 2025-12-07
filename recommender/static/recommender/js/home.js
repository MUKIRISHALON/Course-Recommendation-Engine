// simple behavior: add shrink class to header on scroll (only if you add a header class)
document.addEventListener('scroll', function(){
  const header = document.querySelector('header');
  if (!header) return;
  if (window.scrollY > 60) header.classList.add('scrolled');
  else header.classList.remove('scrolled');
});
