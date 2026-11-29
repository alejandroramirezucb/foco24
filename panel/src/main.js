import { mount } from "svelte";
import App from "./App.svelte";
import "./estilos/tokens.css";
import "./estilos/base.css";

export default mount(App, { target: document.getElementById("app") });
