/* The two screens of the starter app. The first real card replaces them.
   "Ideas" is a small working example, "Parts" shows every building block once. */

async function ideasScreen(view) {
  view.innerHTML = `<div class="head"><h1>Ideas</h1></div><div class="stack"><div class="list stack"></div></div>`;
  const list = $('.list', view);
  let word = '', newest = 0;

  const line = idea => {
    const box = make(`<div class="item" data-key="${idea.id}"><div><b>${safe(idea.name)}</b><span class="help">For ${safe(idea.audience)}</span></div><button type="button" class="round dots" aria-haspopup="menu" aria-label="More for ${safe(idea.name)}"></button></div>`);
    $('.dots', box).onclick = event => menu(event.currentTarget, [['Delete', () => remove(idea), 'bad']]);
    return box;
  };
  const draw = async () => {
    const mine = ++newest, { ideas } = await send('ideas', { word });
    if (mine !== newest) return; // answers can overtake each other, only the last search counts
    glide(list, () => {
      const old = new Map([...list.children].map(n => [n.dataset.key, n]));
      list.replaceChildren(...ideas.map(idea => old.get(String(idea.id)) || line(idea)));
      if (ideas.length) return;
      const empty = make(`<div class="empty"><h2>${word ? 'Nothing found' : 'No ideas yet'}</h2><p>${word ? `No idea contains “${safe(word)}”.` : 'Write down the first one. A few words are enough.'}</p></div>`);
      list.append(empty);
    });
  };
  const add = () => sheet('New idea', (body, { close, wrong }) => {
    body.innerHTML = '<label class="field"><span>What is the idea?</span><input name="name" maxlength="80" autocomplete="off"></label><label class="field"><span>Who is it for?</span><input name="audience" maxlength="40" autocomplete="off"></label>';
    const value = name => $(`[name=${name}]`, body).value;
    const save = button('Save idea', 'main wide', box => attempt(box, async () => {
      await send('add', { name: value('name'), audience: value('audience') });
      close();
      await draw();
      notice('Idea saved');
    }, wrong));
    body.append(save);
    body.closest('form').onsubmit = event => { event.preventDefault(); save.click(); };
  });
  const remove = idea => sheet('Delete this idea?', (body, { close, wrong }) => {
    body.append(make(`<p>“${safe(idea.name)}” cannot be brought back.</p>`), hold('Hold to delete', box => attempt(box, async () => {
      await send('remove', { id: idea.id });
      close();
      await draw();
      notice('Idea deleted');
    }, wrong)));
  });

  $('.head', view).append(search('Search ideas', text => { word = text; draw().catch(problem => notice(problem.message)); }), button('Add idea', 'main', add));
  list.innerHTML = waiting(3);
  await draw();
}

function partsScreen(view) {
  view.innerHTML = '<div class="head"><h1>Parts</h1></div><p class="help">Every building block once. Use these instead of inventing new ones.</p><div class="stack columns" style="margin-top:14px"></div>';
  const part = (title, rule, ...things) => {
    const card = make(`<section class="card stack"><div><h2>${title}</h2><p class="help">${rule}</p></div></section>`);
    card.append(...things);
    $('.columns', view).append(card);
  };
  const row = (...things) => { const box = make('<div class="row"></div>'); box.append(...things); return box; };

  part('Buttons', 'One main button per screen. The text says what happens.',
    row(button('Save idea', 'main', () => notice('Saved')), button('Cancel', '', () => notice('Nothing was changed'))));
  const choice = make('<div></div>');
  part('One choice', 'For two to five short options. The pill glides.', choice);
  pills(choice, ['Week', 'Month', 'Year'], () => {});
  part('Switch', 'For on and off. It works at once, without a save button.', toggle('Show finished ideas', true, () => {}));
  part('Field', 'The name stands above, never only inside.', make('<label class="field"><span>Name</span><input placeholder="For example Sam Taylor" autocomplete="off"></label>'),
    row(make('<label class="field"><span>Reference</span><input placeholder="RUN-12" autocomplete="off"></label>'), button('Check', '', () => notice('A field and its button stand on one line'))));
  part('Progress in the button', 'For a job with countable parts.', button('Update prices', 'wide', box => progress(box, 4, () => wait(450), 'Up to date')));
  part('Hold to confirm', 'For everything that cannot be taken back.', hold('Hold to delete', () => notice('Deleted. Only an example')));
  const place = make('<div></div>');
  part('Steps', 'For a job of more than two seconds. At most seven steps.', button('Start the job', 'wide', box => attempt(box, () =>
    steps(place, 'Checking the ideas', [['Reading the ideas', 1], ['Comparing them', 1], ['Writing the result', 1]], () => send('slow_job')).then(answer => notice(answer.text)))), place);
  part('How to use', 'Beside the fields of a screen that needs an explanation.', guide(
    ['Tap <b>Add idea</b>.', 'Write the idea in a <b>few words</b>.', 'Say <b>who</b> it is for.', 'Tap <b>Save idea</b>.'], 'Tip: one idea per line is easier to find again.'));
  part('Closed panel', 'For things that only some people need.', panel('Examples', make('<p>A list with two or three good examples.</p>')));
  part('Empty', 'Say what belongs here and how to start.', make('<div class="empty"><h2>No ideas yet</h2><p>Write down the first one.</p></div>'));
}

screens({ Ideas: ['list', ideasScreen], Parts: ['shapes', partsScreen] });
