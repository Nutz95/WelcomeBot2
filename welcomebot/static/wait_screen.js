/**Cover the stage while the model is writing the next step.*/

export class WaitScreen {
  /**Bind the overlay. It stays hidden until the visit is thinking.*/

  constructor(root) {
    this._root = root;
    this._buddy = root.querySelector(".wait-buddy");
    this._avatar = document.getElementById("wait-avatar");
    this._title = document.getElementById("wait-title");
    this._hint = document.getElementById("wait-hint");
    this._shown = !root.hidden;
    this._titleText = "";
    this._hintText = "";
    this._avatarSrc = "";
  }

  /**Show or hide the buddy, and refresh the wait copy.*/
  render(visible, title, hint, avatar, motion) {
    if (title !== this._titleText) {
      this._titleText = title;
      this._title.textContent = title;
    }
    const hintChanged = hint !== this._hintText;
    if (hintChanged) {
      this._hintText = hint;
      this._hint.textContent = hint;
    }
    this._paintFace(avatar || "", motion);
    const play = Boolean(avatar);
    this._hint.classList.toggle("wait-screen__hint--play", play);
    const becomingVisible = visible && !this._shown;
    if (visible !== this._shown) {
      this._shown = visible;
      this._root.hidden = !visible;
    }
    if (visible && play && (hintChanged || becomingVisible)) {
      this._replayHint();
    }
  }

  _replayHint() {
    this._hint.classList.remove("wait-screen__hint--pop");
    void this._hint.offsetWidth;
    this._hint.classList.add("wait-screen__hint--pop");
  }

  _paintFace(avatar, motion) {
    const custom = avatar !== "";
    if (this._buddy) {
      this._buddy.hidden = custom;
    }
    if (!this._avatar) {
      return;
    }
    this._avatar.hidden = !custom;
    if (!custom || avatar === this._avatarSrc) {
      return;
    }
    if (motion === "") {
      throw new Error("guide motion is missing");
    }
    this._avatarSrc = avatar;
    this._avatar.src = avatar;
    this._avatar.className = `wait-avatar wait-avatar--${motion}`;
  }
}
