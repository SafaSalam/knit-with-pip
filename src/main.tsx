import { render } from 'preact';
import '@fontsource/jersey-15/latin-400.css';
import './styles.css';
import { App } from './app';
import { preload, retryPictures } from './art';

retryPictures();
preload();
render(<App />, document.getElementById('app')!);
