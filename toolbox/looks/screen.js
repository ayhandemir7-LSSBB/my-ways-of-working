// One real screen of this project with invented data, built with the parts of frontend/ui.js. Example: an app for the news.
screens({
  Today: ['list', async view => {
    view.innerHTML = '<div class="head"><h1>Today</h1></div><div class="stack"><div class="choice"></div><p class="help">Friday, 1 January. All in two minutes.</p><div class="list stack"></div></div>';
    $('.head', view).append(button('Read to me', 'main', () => {}));
    pills($('.choice', view), ['All', 'City', 'Money', 'Travel'], () => {});
    for (const [title, kind, time] of [['Night train to Paris is back', 'Travel', 35], ['Twelve new parks for the city', 'City', 25], ['Why bread gets cheaper', 'Money', 30], ['Libraries stay open on Sundays', 'City', 30]])
      $('.list', view).append(make(`<div class="item"><div><b>${title}</b><span class="help">${kind}, ${time} seconds</span></div><button type="button" class="round dots" aria-label="More for ${title}"></button></div>`));
  }],
  Saved: ['gift', async () => {}],
  Topics: ['sliders-horizontal', async () => {}],
});
