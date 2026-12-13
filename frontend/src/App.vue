<template>
  <header><strong>Cap Stage</strong>
    <RouterLink to="/">{{ $t('offers') }}</RouterLink>
    <RouterLink to="/suivis">{{ $t('trackings') }}</RouterLink>
  </header>
  <main><RouterView /></main>
</template>

<style>
body { margin: 0; font: 16px/1.5 system-ui, sans-serif; color: #1c2430; background: #f5f7fa; }
header { display: flex; gap: 1.5rem; padding: 1rem; background: #fff; border-bottom: 1px solid #ccd3dd; }
main { max-width: 70rem; margin: auto; padding: 1rem; }
input, select, textarea, button, .button { font: inherit; padding: .5rem; border: 1px solid #8994a5; border-radius: 4px; background: #fff; color: inherit; }
button, .button { cursor: pointer; text-decoration: none; }
label { display: grid; margin-bottom: .75rem; }
article, aside { background: #fff; border: 1px solid #ccd3dd; border-radius: 6px; padding: 1rem; margin-bottom: 1rem; }
.layout { display: grid; grid-template-columns: 17rem 1fr; gap: 1rem; align-items: start; }
.row { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
.text { white-space: pre-line; }
@media (max-width: 700px) { .layout { grid-template-columns: 1fr; } }
</style>
