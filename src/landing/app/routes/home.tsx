export function meta() {
  return [
    { title: __LANDING__.publicName },
    { name: "description", content: __LANDING__.description },
  ];
}

export default function Home() {
  return (
    <main>
      <h1>{__LANDING__.publicName}</h1>
      <p>{__LANDING__.description}</p>
      <p>
        <a href={__LANDING__.appUrl}>Open the app</a>
      </p>
    </main>
  );
}
