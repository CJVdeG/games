(() => {
  'use strict';
  const conditions = [
    {
      short: 'Gold bridge', title: 'The golden bridge', place: 'Gunung Ledang',
      prompt: 'Span the ravine on the way from Melaka to the mountain.',
      cue: 'Drop the golden span when both ends line up with the bright posts.',
      action: 'Drop span', begin: 'Start bridge', missed: 'Just wide of the ledge',
      complete: 'The golden bridge holds', after: 'The first crossing reaches the mountain. The princess asks for a silver bridge for the journey home.'
    },
    {
      short: 'Silver bridge', title: 'The silver bridge', place: 'The return crossing',
      prompt: 'Build the return crossing, from the mountain to Melaka.',
      cue: 'Watch the nearer pair of posts. Drop the silver span directly above them.',
      action: 'Drop span', begin: 'Start silver bridge', missed: 'Just wide of the ledge',
      complete: 'Both bridges stand', after: 'Below the bridge, a mosquito hums over seven brass trays. Each tray needs one last heart.'
    },
    {
      short: 'Mosquito hearts', title: 'Seven trays of mosquito hearts', place: 'The riverbank', unit: 'Trays',
      prompt: 'Each brass tray needs its last tiny heart. Catch one for each of the seven.',
      cue: 'Catch the flying heart when its centre is between the tray markers.',
      action: 'Catch heart', begin: 'Gather hearts', missed: 'The heart flew past',
      complete: 'Seven brass trays are full', after: 'The next hearts are smaller still. You will need the magnifying lens.'
    },
    {
      short: 'Kuman hearts', title: 'Seven trays of kuman hearts', place: 'The magnifying glass', unit: 'Trays',
      prompt: 'The hearts of kuman, tiny creatures, barely show in the glass. Find one for each tray.',
      cue: 'Focus when the tiny heart passes between the marks inside the lens.',
      action: 'Focus lens', begin: 'Use the lens', missed: 'The heart slipped out of focus',
      complete: 'The tiny hearts are counted', after: 'The trays are full. At the spring, seven empty jars wait for a different offering.'
    },
    {
      short: 'Tears', title: 'Seven jars of tears', place: 'The spring', unit: 'Jars',
      prompt: 'The fifth condition calls for seven jars of young women’s tears.',
      cue: 'Watch the surface rise and fall. Cork each jar when the water reaches the marked band.',
      action: 'Cork jar', begin: 'Fill the jars', missed: 'The water missed the mark',
      complete: 'Seven tear jars are sealed', after: 'Next come the green areca nuts. Their juice fills the next set of jars.'
    },
    {
      short: 'Areca juice', title: 'Seven jars of young areca juice', place: 'The areca grove', unit: 'Jars',
      prompt: 'Measure out the juice of young areca nuts, one jar at a time.',
      cue: 'Cork each jar as the juice reaches the marked band. The level changes a little faster here.',
      action: 'Cork jar', begin: 'Measure the juice', missed: 'The measure was off',
      complete: 'The last jar is stoppered', after: 'One condition remains. A royal bowl waits for its crimson seal.'
    },
    {
      short: 'Royal bowl', title: 'The prince’s bowl', place: 'The royal court',
      prompt: 'The final demand is a bowl of the prince’s blood.',
      cue: 'The crimson seal stands for the final demand. Stamp it when it lines up with the mark on the lid.',
      action: 'Stamp the seal', begin: 'Seal the bowl', missed: 'The seal slipped to one side',
      complete: 'The seven conditions are complete', after: 'Both bridges span the ravine. The trays, jars and sealed bowl stand before the princess. The mountain keeps her answer.'
    }
  ];
  Object.assign(globalThis, {LedangConditions: Object.freeze(conditions.map(Object.freeze))});
})();
