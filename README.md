# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-fro/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> Radio FRO

The free radio of Linz in Austria for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): music, culture and politics made by the
town's own people in many languages, with the programmes about a week ahead, and recordings. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the station plays without it.

This is an alpha. It is not made or approved by Radio FRO.

## Examples

- "Was läuft auf Radio FRO?"
- "What is on Radio FRO?", "when is Radio Polonia on the radio?"
- "Play Radio FRO"
- "Spiel die letzte Folge von FROzine", "spiel FROzine vom 22. Dezember"

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

## You turn it on yourself

[Radio FRO](https://www.fro.at/impressum) expressly welcomes the use of its site's own texts, with the source, the author and a link. So who makes a
programme is shown with it, and Radio FRO as its sender. Texts that clearly come from someone else aren't covered.

The recordings are on [cba.media](https://cba.media), the free radios' own archive, with a podcast feed for each series. Its
[terms](https://cba.media/?p=727254) are for personal use, and each recording has its maker's own licence there.

The provider is off until you have read that and turned it on. It

- reads one page a day, and the archive when you ask for a programme that has been,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from the station's own address. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `fro` in `accepted`. It has no other settings.

First read [what Radio FRO says](https://www.fro.at/impressum) and [You turn it on yourself](#you-turn-it-on-yourself) above.
Turning it on means you have read and accept them:

```json
{
  "accepted": ["fro"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

The programmes can't be read by other web pages. In Emkay in a browser the stations can be played, and the programmes are borrowed from the
radio skill in the house, when you have an Emkay Home.

## Languages

The programmes' texts are mostly in German. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #austria #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-fro/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. The programmes' texts are by Radio FRO ([fro.at](https://www.fro.at)) and the makers named with them.
