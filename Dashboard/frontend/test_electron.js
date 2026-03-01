const electron = require('electron');
console.log('ELECTRON_RUN_AS_NODE:', process.env.ELECTRON_RUN_AS_NODE);
console.log('Electron require result type:', typeof electron);
console.log('Is app available?', !!electron.app);
if (electron.app) {
    console.log('App is available. Quitting.');
    electron.app.quit();
} else {
    console.log('App is undefined. Content:', electron);
}
