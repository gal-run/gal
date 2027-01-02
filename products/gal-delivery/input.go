package delivery

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"unicode/utf8"
)

// MaxInput limits each input document independently.
const MaxInput = 64 << 10

// Require exact lowercase keys before struct decoding, which otherwise accepts
// case-insensitive aliases and repeated keys. The only child object is actions.
func fields(d *json.Decoder, top bool) error {
	t, err := d.Token()
	if err != nil || t != json.Delim('{') {
		return errors.New("expected a JSON object")
	}
	seen := map[string]bool{}
	for d.More() {
		k, err := d.Token()
		key, ok := k.(string)
		if err != nil || !ok || !name.MatchString(key) || seen[key] {
			return errors.New("invalid or repeated key")
		}
		seen[key] = true
		if top && key == "actions" {
			if err := fields(d, false); err != nil {
				return err
			}
		} else {
			v, err := d.Token()
			if err != nil || v == nil {
				return errors.New("missing value")
			}
			if _, nested := v.(json.Delim); nested {
				return errors.New("unexpected nested value")
			}
		}
	}
	t, err = d.Token()
	if err != nil || t != json.Delim('}') {
		return errors.New("incomplete object")
	}
	return nil
}

func decode(r io.Reader, out any) error {
	data, err := io.ReadAll(io.LimitReader(r, MaxInput+1))
	if err != nil {
		return err
	}
	if len(data) > MaxInput || !utf8.Valid(data) {
		return errors.New("oversized or invalid UTF-8 input")
	}
	d := json.NewDecoder(bytes.NewReader(data))
	d.UseNumber()
	if err := fields(d, true); err != nil {
		return err
	}
	if _, err := d.Token(); err != io.EOF {
		return errors.New("trailing input")
	}
	d = json.NewDecoder(bytes.NewReader(data))
	d.DisallowUnknownFields()
	if err := d.Decode(out); err != nil {
		return errors.New("unknown field or wrong type")
	}
	return nil
}

// Read parses two documents. Supply the policy separately from the observation.
// Neither document can contain an approval.
func Read(policy, observation io.Reader) (Policy, Observation, error) {
	var p Policy
	var o Observation
	if err := decode(policy, &p); err != nil {
		return Policy{}, Observation{}, err
	}
	if err := decode(observation, &o); err != nil {
		return Policy{}, Observation{}, err
	}
	if err := validate(p, o); err != nil {
		return Policy{}, Observation{}, err
	}
	return p, o, nil
}
