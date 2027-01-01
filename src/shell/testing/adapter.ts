// Where the pages find `#adapter` in a test, which puts one of its own in its place.
export async function init(): Promise<void> {}

export async function frontDoorUrl(): Promise<string> {
  throw new Error("The test has to say where the front door is");
}

export const quit: (() => void) | null = null;
