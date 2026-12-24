package main

import (
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net/url"
	"strconv"
	"strings"

	"github.com/gal-run/gal/products/gal/services/internal/github"
)

// GitHub is the app that is registered there, and where it is.
type GitHub struct {
	github.Site
	ID, Secret string
	// Back is where GitHub sends people back to.
	Back string
}

// address is where a person says yes. challenge is the sum of a secret that only their browser and this service will have.
func (g GitHub) address(state, challenge string, choose bool) string {
	q := url.Values{"client_id": {g.ID}, "redirect_uri": {g.Back}, "scope": {"read:user read:org"}, "state": {state}, "code_challenge": {challenge}, "code_challenge_method": {"S256"}}
	if choose {
		q.Set("prompt", "select_account")
	}
	return g.Address + "/login/oauth/authorize?" + q.Encode()
}

type account struct {
	ID    int64  `json:"id"`
	Login string `json:"login"`
}

// person asks who came back with this code, and in which organizations they are now. The token that GitHub gives for that is given back at once.
func (g GitHub) person(ctx context.Context, code, verifier string) (who account, in []Team, err error) {
	form := url.Values{"client_id": {g.ID}, "client_secret": {g.Secret}, "code": {code}, "redirect_uri": {g.Back}, "code_verifier": {verifier}}
	var got struct {
		Token string `json:"access_token"`
		Error string `json:"error"`
	}
	if err := g.Ask(ctx, "POST", g.Address+"/login/oauth/access_token", "", strings.NewReader(form.Encode()), &got, [2]string{"Content-Type", "application/x-www-form-urlencoded"}); err != nil {
		return who, nil, err
	}
	if got.Token == "" {
		return who, nil, fmt.Errorf("GitHub gave no token: %.80q", got.Error)
	}
	defer g.giveBack(ctx, got.Token)
	if err := g.Ask(ctx, "GET", g.API()+"/user", got.Token, nil, &who); err != nil {
		return who, nil, err
	}
	if who.ID <= 0 || who.Login == "" {
		return who, nil, errors.New("GitHub didn't say who this is")
	}
	const each = 100
	for page := 1; ; page++ {
		var some []struct {
			State        string  `json:"state"`
			Role         string  `json:"role"`
			Organization account `json:"organization"`
		}
		if err := g.Ask(ctx, "GET", g.API()+"/user/memberships/orgs?state=active&per_page="+strconv.Itoa(each)+"&page="+strconv.Itoa(page), got.Token, nil, &some); err != nil {
			return who, nil, err
		}
		for _, one := range some {
			// Who only pays the bills, or was only invited, isn't in the team.
			if one.State == "active" && (one.Role == admin || one.Role == member) && one.Organization.ID > 0 && one.Organization.Login != "" {
				in = append(in, Team{"o" + strconv.FormatInt(one.Organization.ID, 10), one.Organization.Login, one.Role})
			}
		}
		if len(some) < each || page == 10 {
			return who, in, nil
		}
	}
}

// giveBack makes the token useless. If that fails, the sign-in still counts: the token was never kept.
func (g GitHub) giveBack(ctx context.Context, token string) {
	body, _ := json.Marshal(map[string]string{"access_token": token})
	word := "Basic " + base64.StdEncoding.EncodeToString([]byte(g.ID+":"+g.Secret))
	answer, err := g.Request(ctx, "DELETE", g.API()+"/applications/"+url.PathEscape(g.ID)+"/token", "", bytes.NewReader(body), [2]string{"Authorization", word})
	if err != nil {
		log.Printf("a token of GitHub wasn't given back: %v", err)
		return
	}
	answer.Body.Close()
}
