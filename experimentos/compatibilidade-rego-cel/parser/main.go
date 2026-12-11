package main
import("encoding/json";"fmt";"os";"sort"; reference "github.com/distribution/reference")
func main(){
 var rows []struct{Image string `json:"image"`}
 if err:=json.NewDecoder(os.Stdin).Decode(&rows);err!=nil{panic(err)}
 unique:=map[string]bool{};for _,r:=range rows{unique[r.Image]=true}
 images:=[]string{};for s:=range unique{images=append(images,s)};sort.Strings(images)
 out:=[]map[string]any{}
 for _,s:=range images{r,err:=reference.ParseNormalizedNamed(s);x:=map[string]any{"image":s,"valid":err==nil};if err!=nil{x["error"]=err.Error()}else{x["normalized"]=r.String();tag,ok:=r.(reference.Tagged);x["explicit_tag"]=ok;if ok{x["tag"]=tag.Tag()}};out=append(out,x)}
 b,err:=json.MarshalIndent(out,"","  ");if err!=nil{panic(err)};fmt.Println(string(b))
}
