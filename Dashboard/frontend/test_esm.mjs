import { app } from 'electron';
console.log('App type:', typeof app);
if (app) {
    console.log('ESM Import SUCCESS');
    app.quit();
} else {
    console.log('ESM Import FAILED');
}
