import { render } from 'preact';
import '@fontsource-variable/quicksand';
import '@fontsource-variable/bodoni-moda/wght-italic.css';
import './styles.css';
import { App } from './app';
import { retryPictures } from './art';

retryPictures();
render(<App />, document.getElementById('app')!);
